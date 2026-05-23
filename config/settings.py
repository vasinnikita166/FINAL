import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "LLM Service API"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Настройки LLM
    LLM_MODEL_NAME: str = "gpt-3.5-turbo"
    LLM_API_KEY: str = os.getenv("LLM_API_KEY")
    LLM_API_TIMEOUT: float = 10.0
    
    # Настройки логирования
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Резервная модель или фолбэк
    LLM_FALLBACK_RESPONSE: str = "I apologize, but I am currently unable to process your request. Please try again later."
    
    # Настройки кеширования
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))  # Время жизни кеша в секундах
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()


