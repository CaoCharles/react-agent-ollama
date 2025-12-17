"""
Configuration settings for ReAct AI Agent Platform
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "ReAct AI Agent Platform"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = True
    
    # Ollama settings
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b"
    OLLAMA_TIMEOUT: int = 120
    
    # LLM parameters
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2048
    LLM_TOP_P: float = 0.9
    
    # ReAct settings
    REACT_MAX_ITERATIONS: int = 10
    REACT_TIMEOUT: int = 60
    
    # Tool settings
    TOOLS_ENABLED: bool = True
    STOCK_API_ENABLED: bool = True
    FOREX_API_ENABLED: bool = True
    WEATHER_API_ENABLED: bool = True
    SEARCH_API_ENABLED: bool = True
    
    # API Keys (optional, for premium APIs)
    OPENWEATHER_API_KEY: Optional[str] = None
    EXCHANGE_RATE_API_KEY: Optional[str] = None
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./react_agent.db"
    
    # CORS
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
