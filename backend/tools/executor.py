"""
Tool Executor
工具執行器，管理所有工具的註冊和執行
"""
from typing import Dict, List, Any, Optional
import logging
import asyncio

from tools.base import BaseTool, ToolResult
from tools.calc_tool import CalculatorTool
from tools.time_tool import TimeTool
from tools.stock_tool import StockTool
from tools.forex_tool import ForexTool
from tools.search_tool import SearchTool
from tools.weather_tool import WeatherTool
from tools.wiki_tool import WikiTool
from tools.translate_tool import TranslateTool

logger = logging.getLogger(__name__)


class ToolExecutor:
    """
    Tool Executor - Plugin-based tool management
    
    Features:
    - Automatic tool registration
    - Unified execution interface
    - Error handling and timing
    """
    
    def __init__(self):
        self.tools: Dict[str, BaseTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register all default tools"""
        default_tools = [
            CalculatorTool(),
            TimeTool(),
            StockTool(),
            ForexTool(),
            SearchTool(),
            WeatherTool(),
            WikiTool(),
            TranslateTool(),
        ]
        
        for tool in default_tools:
            self.register(tool)
        
        logger.info(f"Registered {len(self.tools)} tools")
    
    def register(self, tool: BaseTool):
        """Register a tool"""
        self.tools[tool.name] = tool
        logger.debug(f"Registered tool: {tool.name}")
    
    def unregister(self, tool_name: str):
        """Unregister a tool"""
        if tool_name in self.tools:
            del self.tools[tool_name]
            logger.debug(f"Unregistered tool: {tool_name}")
    
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Get a tool by name"""
        return self.tools.get(name)
    
    def get_tool_list(self) -> List[Dict[str, Any]]:
        """Get list of all tools with their info"""
        return [tool.to_dict() for tool in self.tools.values() if tool.enabled]
    
    def get_tool_descriptions(self) -> str:
        """Get formatted tool descriptions for system prompt"""
        descriptions = []
        for tool in self.tools.values():
            if tool.enabled:
                desc = f"- {tool.name}: {tool.description}\n  用法: {tool.usage}"
                if tool.examples:
                    desc += f"\n  範例: {', '.join(tool.examples[:2])}"
                descriptions.append(desc)
        return "\n".join(descriptions)
    
    def execute(self, tool_name: str, params: str) -> ToolResult:
        """
        Execute a tool synchronously
        
        Args:
            tool_name: Name of the tool
            params: Parameters string
            
        Returns:
            ToolResult with execution result
        """
        tool = self.tools.get(tool_name.lower())
        
        if not tool:
            return ToolResult(
                success=False,
                error=f"未知的工具: {tool_name}。可用工具: {', '.join(self.tools.keys())}"
            )
        
        if not tool.enabled:
            return ToolResult(
                success=False,
                error=f"工具 {tool_name} 已停用"
            )
        
        return tool.execute(params)
    
    async def execute_async(self, tool_name: str, params: str) -> ToolResult:
        """
        Execute a tool asynchronously
        
        Args:
            tool_name: Name of the tool
            params: Parameters string
            
        Returns:
            ToolResult with execution result
        """
        tool = self.tools.get(tool_name.lower())
        
        if not tool:
            return ToolResult(
                success=False,
                error=f"未知的工具: {tool_name}。可用工具: {', '.join(self.tools.keys())}"
            )
        
        if not tool.enabled:
            return ToolResult(
                success=False,
                error=f"工具 {tool_name} 已停用"
            )
        
        return await tool.execute_async(params)
    
    def test_tool(self, tool_name: str, params: str) -> Dict[str, Any]:
        """
        Test a specific tool
        
        Args:
            tool_name: Name of the tool
            params: Test parameters
            
        Returns:
            Dict with test results
        """
        result = self.execute(tool_name, params)
        
        return {
            "tool": tool_name,
            "params": params,
            "success": result.success,
            "result": result.data if result.success else None,
            "error": result.error if not result.success else None,
            "execution_time_ms": result.execution_time_ms
        }


# Global executor instance
tool_executor = ToolExecutor()
