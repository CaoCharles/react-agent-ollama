"""
Tools API Routes
工具管理 API 端點
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging

from tools.executor import tool_executor

logger = logging.getLogger(__name__)

router = APIRouter()


class ToolTestRequest(BaseModel):
    """Tool test request body"""
    params: str


@router.get("/tools")
async def list_tools():
    """
    Get list of all available tools
    
    Returns tool name, description, usage, examples, and enabled status
    """
    tools = tool_executor.get_tool_list()
    return {
        "tools": tools,
        "total": len(tools)
    }


@router.get("/tools/{tool_name}")
async def get_tool(tool_name: str):
    """Get information about a specific tool"""
    tool = tool_executor.get_tool(tool_name.lower())
    
    if not tool:
        raise HTTPException(
            status_code=404,
            detail=f"Tool not found: {tool_name}"
        )
    
    return tool.to_dict()


@router.post("/tools/{tool_name}/test")
async def test_tool(tool_name: str, request: ToolTestRequest):
    """
    Test a specific tool with given parameters
    
    Returns the tool execution result
    """
    tool = tool_executor.get_tool(tool_name.lower())
    
    if not tool:
        raise HTTPException(
            status_code=404,
            detail=f"Tool not found: {tool_name}"
        )
    
    result = tool_executor.test_tool(tool_name, request.params)
    return result


@router.post("/tools/{tool_name}/enable")
async def enable_tool(tool_name: str):
    """Enable a tool"""
    tool = tool_executor.get_tool(tool_name.lower())
    
    if not tool:
        raise HTTPException(
            status_code=404,
            detail=f"Tool not found: {tool_name}"
        )
    
    # Note: In a real implementation, this would persist the setting
    return {"status": "enabled", "tool": tool_name}


@router.post("/tools/{tool_name}/disable")
async def disable_tool(tool_name: str):
    """Disable a tool"""
    tool = tool_executor.get_tool(tool_name.lower())
    
    if not tool:
        raise HTTPException(
            status_code=404,
            detail=f"Tool not found: {tool_name}"
        )
    
    # Note: In a real implementation, this would persist the setting
    return {"status": "disabled", "tool": tool_name}
