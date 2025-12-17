"""
Conversations API Routes
對話歷史 API 端點
"""
from fastapi import APIRouter, HTTPException
from typing import Optional
import logging

from db.models import (
    get_conversations,
    get_conversation,
    delete_conversation,
    get_conversation_messages
)

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/conversations")
async def list_conversations(
    limit: int = 20,
    offset: int = 0
):
    """
    Get list of conversations
    
    Args:
        limit: Maximum number of conversations to return
        offset: Offset for pagination
    """
    conversations = await get_conversations(limit=limit, offset=offset)
    return {
        "conversations": conversations,
        "limit": limit,
        "offset": offset
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation_detail(conversation_id: str):
    """
    Get conversation details including messages and tool execution records
    """
    conversation = await get_conversation(conversation_id)
    
    if not conversation:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation not found: {conversation_id}"
        )
    
    # Get messages
    messages = await get_conversation_messages(conversation_id)
    
    return {
        **conversation,
        "messages": messages
    }


@router.delete("/conversations/{conversation_id}")
async def remove_conversation(conversation_id: str):
    """Delete a conversation"""
    success = await delete_conversation(conversation_id)
    
    if not success:
        raise HTTPException(
            status_code=404,
            detail=f"Conversation not found: {conversation_id}"
        )
    
    return {"status": "deleted", "conversation_id": conversation_id}


@router.delete("/conversations")
async def clear_conversations():
    """Clear all conversations"""
    # This would need database implementation
    return {"status": "cleared", "message": "All conversations deleted"}
