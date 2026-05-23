import asyncio
import openai
import logging
import json
from typing import Dict, Any, Optional
from pydantic import BaseModel
from config.settings import settings
from config.cache import llm_cache


# Настройка логгера
logger = logging.getLogger(__name__)


class APIError(BaseModel):
    type: str
    message: str
    code: Optional[int] = None

async def call_llm_api(prompt: str) -> Optional[str]:
    """
    Асинхронный вызов OpenAI API с таймаутом, детальной обработкой ошибок и кешированием.
    Возвращает текст ответа или None при ошибке.
    """
    # Генерируем ключ кеша на основе входных данных
    cache_key = llm_cache._generate_key(prompt=prompt, model=settings.LLM_MODEL_NAME)
    
    # Проверяем кеш
    cached_result = llm_cache.get(cache_key)
    if cached_result is not None:
        logger.info("Cache hit", extra={"event": "cache_hit", "cache_key": cache_key})
        return cached_result
    
    logger.info("Cache miss, calling LLM API", extra={"event": "cache_miss", "model": settings.LLM_MODEL_NAME})
    try:
        
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: openai.chat.completions.create(
                model=settings.LLM_MODEL_NAME,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                timeout=settings.LLM_API_TIMEOUT
            )
        )
        
        content = response.choices[0].message.content.strip()
        
        # Сохраняем результат в кеш
        llm_cache.set(cache_key, content)
        
        logger.info("LLM API call successful", extra={"event": "llm_call_success", "response_length": len(content)})
        return content
        
    except openai.APIConnectionError as e:
        logger.error("LLM API connection error", extra={
            "event": "llm_call_error", 
            "type": "connection_error", 
            "error": str(e)
        })
        return None
        
    except openai.APITimeoutError as e:
        logger.error("LLM API timeout", extra={
            "event": "llm_call_error", 
            "type": "timeout_error", 
            "timeout": settings.LLM_API_TIMEOUT,
            "error": str(e)
        })
        return None
        
    except openai.AuthenticationError as e:
        logger.error("LLM API authentication failed", extra={
            "event": "llm_call_error", 
            "type": "auth_error", 
            "error": str(e)
        })
        return None
        
    except openai.BadRequestError as e:
        logger.error("LLM API bad request", extra={
            "event": "llm_call_error", 
            "type": "validation_error", 
            "error": str(e)
        })
        return None
        
    except Exception as e:
        logger.error("Unexpected error during LLM API call", extra={
            "event": "llm_call_error", 
            "type": "internal_error", 
            "error": str(e),
            "error_type": type(e).__name__
        })
        return None



def build_prompt(system_message: str, user_message: str) -> str:
    """
    Формирование промпта из system и user сообщений.
    """
    return f"<|system|>\n{system_message}<|/system|>\n<|user|>\n{user_message}<|/user|>\n<|assistant|>"



async def generate_response(processed_data: Dict[str, Any]) -> str:
    """
    Генерация ответа на основе обработанных данных с использованием LLM.
    При недоступности модели ��озвращает фолбэк.
    """
    original_query = processed_data.get("original_query", "")
    context = processed_data.get("context", {})
    
    system_message = "You are a helpful assistant. Use the provided context to answer the user's question concisely and accurately. If the context is insufficient, say so."
    user_message = f"Question: {original_query}\n\nContext: {json.dumps(context, ensure_ascii=False, indent=2)}"
    
    logger.info("Generating response", extra={
        "event": "generate_start",
        "query": original_query,
        "context_keys": list(context.keys())
    })
    
    prompt = build_prompt(system_message, user_message)
    
    # Вызов LLM
    response = await call_llm_api(prompt)
    
    if response is None:
        logger.warning("LLM response failed, using fallback", extra={
            "event": "fallback_used",
            "fallback_response": settings.LLM_FALLBACK_RESPONSE
        })
        response = settings.LLM_FALLBACK_RESPONSE
    
    logger.info("Response generated", extra={
        "event": "generate_success",
        "response_length": len(response)
    })
    
    return response
