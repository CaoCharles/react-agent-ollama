"""
Models API Routes
LLM 模型管理 API 端點
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import logging

from llm.ollama_client import ollama_client
from config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


class SwitchModelRequest(BaseModel):
    """Model switch request"""
    model: str


@router.get("/models")
async def list_models():
    """
    Get list of available Ollama models
    """
    try:
        models = await ollama_client.list_models()
        
        # Format model list
        formatted_models = []
        for model in models:
            formatted_models.append({
                "name": model.get("name"),
                "size": model.get("size"),
                "modified_at": model.get("modified_at"),
                "is_current": model.get("name") == settings.OLLAMA_MODEL
            })
        
        return {
            "models": formatted_models,
            "current_model": settings.OLLAMA_MODEL,
            "total": len(formatted_models)
        }
        
    except Exception as e:
        logger.error(f"Failed to list models: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Failed to connect to Ollama: {str(e)}"
        )


@router.post("/models/switch")
async def switch_model(request: SwitchModelRequest):
    """
    Switch to a different model
    
    Note: This changes the default model for new conversations
    """
    # Verify model exists
    models = await ollama_client.list_models()
    model_names = [m.get("name") for m in models]
    
    if request.model not in model_names:
        raise HTTPException(
            status_code=404,
            detail=f"Model not found: {request.model}. Available: {model_names}"
        )
    
    # Update settings (in memory only - would need persistence for production)
    settings.OLLAMA_MODEL = request.model
    
    logger.info(f"Switched model to: {request.model}")
    
    return {
        "status": "switched",
        "model": request.model,
        "message": f"Default model changed to {request.model}"
    }


@router.get("/models/current")
async def get_current_model():
    """Get the current default model"""
    return {
        "model": settings.OLLAMA_MODEL,
        "ollama_url": settings.OLLAMA_BASE_URL
    }


@router.get("/models/health")
async def check_ollama_health():
    """Check Ollama server health"""
    is_healthy = await ollama_client.health_check()
    
    if not is_healthy:
        raise HTTPException(
            status_code=503,
            detail="Ollama server is not reachable"
        )
    
    return {
        "status": "healthy",
        "ollama_url": settings.OLLAMA_BASE_URL,
        "model": settings.OLLAMA_MODEL
    }
