"""
Chat API Routes
聊天 API 端點，支援 SSE 串流
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import json
import asyncio
import logging

from core.react_engine import react_engine
from db.models import save_conversation, save_message

logger = logging.getLogger(__name__)

router = APIRouter()


class ChatRequest(BaseModel):
    """Chat request body"""
    conversation_id: Optional[str] = None
    message: str = Field(..., min_length=1)
    model: Optional[str] = None
    options: Optional[Dict[str, Any]] = Field(default_factory=dict)
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "台積電今天股價多少？換算成日幣大概是多少？",
                "model": "llama3.1:8b",
                "options": {
                    "temperature": 0.7,
                    "tools_enabled": True
                }
            }
        }


class StopRequest(BaseModel):
    """Stop generation request"""
    conversation_id: str


# Store for active generation tasks
active_generations: Dict[str, asyncio.Task] = {}


@router.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat with ReAct Agent using SSE streaming
    
    Returns Server-Sent Events with:
    - type: stream/thought/action/observation/answer/error/done
    - content: The actual content
    """
    logger.info(f"Chat request: {request.message[:50]}...")
    
    async def generate():
        """SSE generator"""
        conversation_id = request.conversation_id
        full_answer = ""
        react_trace = []
        
        try:
            # Run ReAct engine
            async for event in react_engine.run(
                user_message=request.message,
                model=request.model,
                options=request.options or {}
            ):
                event_type = event.get("type", "unknown")
                
                # Track answer for saving
                if event_type == "answer":
                    full_answer = event.get("content", "")
                
                if event_type == "done":
                    react_trace = event.get("react_trace", [])
                    # Generate conversation ID if not provided
                    if not conversation_id:
                        import uuid
                        conversation_id = str(uuid.uuid4())
                    event["conversation_id"] = conversation_id
                
                # Format as SSE
                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
                
                # Small delay to prevent overwhelming client
                await asyncio.sleep(0.01)
            
            # Save to database (async)
            try:
                await save_message(
                    conversation_id=conversation_id,
                    user_message=request.message,
                    assistant_message=full_answer,
                    react_trace=react_trace,
                    model=request.model
                )
            except Exception as e:
                logger.error(f"Failed to save message: {e}")
                
        except asyncio.CancelledError:
            logger.info("Generation cancelled")
            yield f"data: {json.dumps({'type': 'cancelled'})}\n\n"
        except Exception as e:
            logger.error(f"Chat error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/chat/stop")
async def stop_generation(request: StopRequest):
    """Stop an active generation"""
    if request.conversation_id in active_generations:
        task = active_generations[request.conversation_id]
        task.cancel()
        del active_generations[request.conversation_id]
        return {"status": "stopped", "conversation_id": request.conversation_id}
    
    return {"status": "not_found", "conversation_id": request.conversation_id}
