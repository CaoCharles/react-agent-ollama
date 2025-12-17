"""
ReAct Output Parser
解析 LLM 輸出中的 Thought、Action、Observation、Answer
"""
import re
from dataclasses import dataclass
from typing import Optional
import logging

logger = logging.getLogger(__name__)


@dataclass
class ActionCall:
    """Represents a tool action call"""
    tool_name: str
    params: str


@dataclass
class ParsedResponse:
    """Parsed LLM response containing ReAct components"""
    thought: Optional[str] = None
    action: Optional[ActionCall] = None
    action_raw: Optional[str] = None
    observation: Optional[str] = None
    answer: Optional[str] = None
    raw_text: str = ""


class ResponseParser:
    """Parser for ReAct format responses"""
    
    # Regex patterns for parsing
    THOUGHT_PATTERN = r"Thought:\s*(.+?)(?=Action:|Answer:|Observation:|$)"
    ACTION_PATTERN = r"Action:\s*(\w+)\[(.+?)\]"
    ANSWER_PATTERN = r"Answer:\s*(.+?)$"
    OBSERVATION_PATTERN = r"Observation:\s*(.+?)(?=Thought:|Action:|Answer:|$)"
    
    def parse(self, text: str) -> ParsedResponse:
        """
        Parse LLM output text into structured components
        
        Args:
            text: Raw LLM output text
            
        Returns:
            ParsedResponse with extracted components
        """
        result = ParsedResponse(raw_text=text)
        
        # Parse Thought
        thought_match = re.search(self.THOUGHT_PATTERN, text, re.DOTALL | re.IGNORECASE)
        if thought_match:
            result.thought = thought_match.group(1).strip()
            logger.debug(f"Parsed thought: {result.thought[:100]}...")
        
        # Parse Action
        action_match = re.search(self.ACTION_PATTERN, text, re.IGNORECASE)
        if action_match:
            result.action = ActionCall(
                tool_name=action_match.group(1).lower(),
                params=action_match.group(2).strip()
            )
            result.action_raw = action_match.group(0)
            logger.debug(f"Parsed action: {result.action.tool_name}[{result.action.params}]")
        
        # Parse Answer
        answer_match = re.search(self.ANSWER_PATTERN, text, re.DOTALL | re.IGNORECASE)
        if answer_match:
            result.answer = answer_match.group(1).strip()
            logger.debug(f"Parsed answer: {result.answer[:100]}...")
        
        # Parse Observation (usually injected by system)
        obs_match = re.search(self.OBSERVATION_PATTERN, text, re.DOTALL | re.IGNORECASE)
        if obs_match:
            result.observation = obs_match.group(1).strip()
        
        return result
    
    def has_action(self, text: str) -> bool:
        """Check if text contains an action"""
        return bool(re.search(self.ACTION_PATTERN, text, re.IGNORECASE))
    
    def has_answer(self, text: str) -> bool:
        """Check if text contains a final answer"""
        return bool(re.search(self.ANSWER_PATTERN, text, re.IGNORECASE))
    
    def extract_action(self, text: str) -> Optional[ActionCall]:
        """Extract just the action from text"""
        match = re.search(self.ACTION_PATTERN, text, re.IGNORECASE)
        if match:
            return ActionCall(
                tool_name=match.group(1).lower(),
                params=match.group(2).strip()
            )
        return None


# Global parser instance
parser = ResponseParser()
