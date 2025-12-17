"""
Base Tool Interface
工具的抽象基礎類
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import time
import logging

logger = logging.getLogger(__name__)


@dataclass
class ToolResult:
    """Result of a tool execution"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    execution_time_ms: int = 0


class BaseTool(ABC):
    """
    Abstract base class for all tools
    
    All tools must implement:
    - name: Tool identifier
    - description: What the tool does
    - usage: How to call the tool
    - run: Execute the tool
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name/identifier"""
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description for LLM"""
        pass
    
    @property
    @abstractmethod
    def usage(self) -> str:
        """Usage format example"""
        pass
    
    @property
    def examples(self) -> List[str]:
        """Example usages"""
        return []
    
    @property
    def enabled(self) -> bool:
        """Whether tool is enabled"""
        return True
    
    @abstractmethod
    def run(self, params: str) -> Dict[str, Any]:
        """
        Execute the tool
        
        Args:
            params: Parameters string from LLM
            
        Returns:
            Result dictionary
        """
        pass
    
    async def run_async(self, params: str) -> Dict[str, Any]:
        """
        Async version of run (default calls sync version)
        Override for true async operations
        """
        return self.run(params)
    
    def execute(self, params: str) -> ToolResult:
        """
        Execute tool with timing and error handling
        
        Args:
            params: Parameters string
            
        Returns:
            ToolResult with success status and data/error
        """
        start_time = time.time()
        
        try:
            result = self.run(params)
            execution_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"Tool {self.name} executed in {execution_time}ms")
            
            return ToolResult(
                success=True,
                data=result,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"Tool {self.name} failed: {e}")
            
            return ToolResult(
                success=False,
                error=str(e),
                execution_time_ms=execution_time
            )
    
    async def execute_async(self, params: str) -> ToolResult:
        """
        Async execute with timing and error handling
        """
        start_time = time.time()
        
        try:
            result = await self.run_async(params)
            execution_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"Tool {self.name} executed in {execution_time}ms")
            
            return ToolResult(
                success=True,
                data=result,
                execution_time_ms=execution_time
            )
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            logger.error(f"Tool {self.name} failed: {e}")
            
            return ToolResult(
                success=False,
                error=str(e),
                execution_time_ms=execution_time
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert tool info to dictionary"""
        return {
            "name": self.name,
            "description": self.description,
            "usage": self.usage,
            "examples": self.examples,
            "enabled": self.enabled
        }
