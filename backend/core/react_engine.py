"""
ReAct Engine
核心推理引擎，實現 Thought → Action → Observation → Answer 循環
"""
import asyncio
import json
import logging
from typing import AsyncGenerator, Dict, Any, List, Optional
from datetime import datetime

from core.parser import ResponseParser, ParsedResponse
from core.prompts import build_system_prompt, TOOL_DESCRIPTION_TEMPLATE
from llm.ollama_client import OllamaClient
from tools.executor import ToolExecutor
from config import settings

logger = logging.getLogger(__name__)


class ReActEngine:
    """
    ReAct (Reasoning and Acting) Engine
    
    實現 LLM 與工具的交互循環：
    1. 接收用戶輸入
    2. LLM 產生 Thought 思考過程
    3. 若需要工具，產生 Action
    4. 執行工具，注入 Observation
    5. 重複直到產生 Answer
    """
    
    def __init__(
        self,
        llm_client: Optional[OllamaClient] = None,
        tool_executor: Optional[ToolExecutor] = None,
        max_iterations: int = None
    ):
        self.llm = llm_client or OllamaClient()
        self.tools = tool_executor or ToolExecutor()
        self.max_iterations = max_iterations or settings.REACT_MAX_ITERATIONS
        self.parser = ResponseParser()
    
    def _build_tool_descriptions(self) -> str:
        """Build formatted tool descriptions for system prompt"""
        descriptions = []
        for tool_info in self.tools.get_tool_list():
            desc = TOOL_DESCRIPTION_TEMPLATE.format(
                name=tool_info["name"],
                description=tool_info["description"],
                usage=tool_info["usage"],
                examples=", ".join(tool_info.get("examples", []))
            )
            descriptions.append(desc)
        return "\n".join(descriptions)
    
    async def run(
        self,
        user_message: str,
        history: List[Dict[str, str]] = None,
        model: str = None,
        options: Dict[str, Any] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Execute ReAct loop for a user message
        
        Args:
            user_message: User's input message
            history: Previous conversation history
            model: Model to use (optional)
            options: LLM options (optional)
            
        Yields:
            SSE events with type and content
        """
        history = history or []
        model = model or settings.OLLAMA_MODEL
        options = options or {}
        
        # Build system prompt with tool descriptions
        tool_descriptions = self._build_tool_descriptions()
        system_prompt = build_system_prompt(tool_descriptions)
        
        # Build messages
        messages = [
            {"role": "system", "content": system_prompt},
            *history,
            {"role": "user", "content": user_message}
        ]
        
        # Track ReAct steps
        react_trace = []
        iteration = 0
        
        logger.info(f"Starting ReAct loop for: {user_message[:50]}...")
        
        while iteration < self.max_iterations:
            iteration += 1
            logger.debug(f"ReAct iteration {iteration}")
            
            # Call LLM
            full_response = ""
            try:
                async for chunk in self.llm.chat_stream(messages, model=model, options=options):
                    full_response += chunk
                    yield {
                        "type": "stream",
                        "content": chunk,
                        "timestamp": datetime.utcnow().isoformat()
                    }
            except Exception as e:
                logger.error(f"LLM error: {e}")
                yield {
                    "type": "error",
                    "content": f"LLM 錯誤: {str(e)}",
                    "timestamp": datetime.utcnow().isoformat()
                }
                yield {"type": "done"}
                return
            
            # Parse response
            parsed = self.parser.parse(full_response)
            
            # Emit thought if present
            if parsed.thought:
                react_trace.append({
                    "type": "thought",
                    "content": parsed.thought,
                    "timestamp": datetime.utcnow().isoformat()
                })
                yield {
                    "type": "thought",
                    "content": parsed.thought,
                    "timestamp": datetime.utcnow().isoformat()
                }
            
            # If there's an action, execute the tool
            if parsed.action:
                tool_name = parsed.action.tool_name
                params = parsed.action.params
                
                # Emit action event
                react_trace.append({
                    "type": "action",
                    "tool": tool_name,
                    "params": params,
                    "timestamp": datetime.utcnow().isoformat()
                })
                yield {
                    "type": "action",
                    "tool": tool_name,
                    "params": params,
                    "raw": parsed.action_raw,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                # Execute tool
                logger.info(f"Executing tool: {tool_name}[{params}]")
                result = await self.tools.execute_async(tool_name, params)
                
                # Format observation
                if result.success:
                    observation_text = json.dumps(result.data, ensure_ascii=False, indent=2)
                else:
                    observation_text = f"Error: {result.error}"
                
                # Emit observation event
                react_trace.append({
                    "type": "observation",
                    "tool": tool_name,
                    "result": result.data if result.success else None,
                    "error": result.error if not result.success else None,
                    "success": result.success,
                    "execution_time_ms": result.execution_time_ms,
                    "timestamp": datetime.utcnow().isoformat()
                })
                yield {
                    "type": "observation",
                    "tool": tool_name,
                    "result": result.data if result.success else None,
                    "error": result.error if not result.success else None,
                    "success": result.success,
                    "execution_time_ms": result.execution_time_ms,
                    "timestamp": datetime.utcnow().isoformat()
                }
                
                # Inject observation into conversation
                messages.append({"role": "assistant", "content": full_response})
                messages.append({"role": "user", "content": f"Observation: {observation_text}"})
                
                continue  # Continue loop for next iteration
            
            # If there's an answer, we're done
            if parsed.answer:
                react_trace.append({
                    "type": "answer",
                    "content": parsed.answer,
                    "timestamp": datetime.utcnow().isoformat()
                })
                yield {
                    "type": "answer",
                    "content": parsed.answer,
                    "timestamp": datetime.utcnow().isoformat()
                }
                yield {
                    "type": "done",
                    "react_trace": react_trace,
                    "total_iterations": iteration,
                    "timestamp": datetime.utcnow().isoformat()
                }
                return
            
            # If neither action nor answer, might be incomplete response
            # Add to messages and try again
            if not parsed.action and not parsed.answer:
                messages.append({"role": "assistant", "content": full_response})
                # Prompt to continue
                messages.append({"role": "user", "content": "請繼續你的回應，給出 Action 或 Answer。"})
        
        # Max iterations reached
        logger.warning(f"Max iterations ({self.max_iterations}) reached")
        yield {
            "type": "error",
            "content": f"達到最大推理次數限制 ({self.max_iterations})",
            "timestamp": datetime.utcnow().isoformat()
        }
        yield {
            "type": "done",
            "react_trace": react_trace,
            "total_iterations": iteration,
            "timestamp": datetime.utcnow().isoformat()
        }


# Global engine instance
react_engine = ReActEngine()
