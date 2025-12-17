"""
Ollama LLM Client
與 Ollama 伺服器通訊的客戶端
"""
import httpx
import json
import logging
from typing import AsyncGenerator, Dict, Any, List, Optional

from config import settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """
    Ollama API Client
    
    Supports:
    - Streaming chat completion
    - Model listing
    - Model info
    """
    
    def __init__(self, base_url: str = None, timeout: int = None):
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT
        self._client = None
    
    @property
    def client(self) -> httpx.AsyncClient:
        """Get or create async HTTP client"""
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=httpx.Timeout(self.timeout)
            )
        return self._client
    
    async def close(self):
        """Close the HTTP client"""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
    
    async def health_check(self) -> bool:
        """Check if Ollama server is reachable"""
        try:
            response = await self.client.get("/")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False
    
    async def list_models(self) -> List[Dict[str, Any]]:
        """List available models"""
        try:
            response = await self.client.get("/api/tags")
            response.raise_for_status()
            data = response.json()
            return data.get("models", [])
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
            return []
    
    async def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        options: Dict[str, Any] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream chat completion from Ollama
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name (defaults to settings)
            options: LLM options (temperature, etc.)
            
        Yields:
            Text chunks from the model
        """
        model = model or settings.OLLAMA_MODEL
        options = options or {}
        
        # Build request payload
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": options.get("temperature", settings.LLM_TEMPERATURE),
                "num_predict": options.get("max_tokens", settings.LLM_MAX_TOKENS),
                "top_p": options.get("top_p", settings.LLM_TOP_P),
            }
        }
        
        logger.debug(f"Calling Ollama with model: {model}")
        
        try:
            async with self.client.stream(
                "POST",
                "/api/chat",
                json=payload,
                timeout=self.timeout
            ) as response:
                response.raise_for_status()
                
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    
                    try:
                        data = json.loads(line)
                        
                        # Extract content from message
                        if "message" in data and "content" in data["message"]:
                            content = data["message"]["content"]
                            if content:
                                yield content
                        
                        # Check if done
                        if data.get("done", False):
                            logger.debug("Stream completed")
                            break
                            
                    except json.JSONDecodeError:
                        logger.warning(f"Failed to parse JSON: {line}")
                        continue
                        
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error from Ollama: {e}")
            raise
        except httpx.TimeoutException:
            logger.error("Ollama request timed out")
            raise
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            raise
    
    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = None,
        options: Dict[str, Any] = None
    ) -> str:
        """
        Non-streaming chat completion
        
        Args:
            messages: List of message dicts
            model: Model name
            options: LLM options
            
        Returns:
            Complete response text
        """
        full_response = ""
        async for chunk in self.chat_stream(messages, model, options):
            full_response += chunk
        return full_response
    
    async def generate(
        self,
        prompt: str,
        model: str = None,
        options: Dict[str, Any] = None
    ) -> AsyncGenerator[str, None]:
        """
        Stream text generation (non-chat format)
        
        Args:
            prompt: Input prompt
            model: Model name
            options: LLM options
            
        Yields:
            Text chunks
        """
        model = model or settings.OLLAMA_MODEL
        options = options or {}
        
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "temperature": options.get("temperature", settings.LLM_TEMPERATURE),
                "num_predict": options.get("max_tokens", settings.LLM_MAX_TOKENS),
            }
        }
        
        async with self.client.stream(
            "POST",
            "/api/generate",
            json=payload,
            timeout=self.timeout
        ) as response:
            response.raise_for_status()
            
            async for line in response.aiter_lines():
                if not line:
                    continue
                    
                try:
                    data = json.loads(line)
                    if "response" in data:
                        yield data["response"]
                    if data.get("done", False):
                        break
                except json.JSONDecodeError:
                    continue


# Global client instance
ollama_client = OllamaClient()
