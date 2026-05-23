from typing import Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
from config.settings import settings


@dataclass
class CacheEntry:
    result: Any
    timestamp: datetime


class InMemoryCache:
    def __init__(self, default_ttl: int = 3600):
        self.cache: dict[str, CacheEntry] = {}
        self.default_ttl = timedelta(seconds=default_ttl)

    def _generate_key(self, *args, **kwargs) -> str:
        """
        Генерирует ключ кеша на основе входных данных и параметров.
        """
        key_parts = []
        for arg in args:
            key_parts.append(str(arg))
        for k, v in sorted(kwargs.items()):
            key_parts.append(f"{k}={v}")
        return "|".join(key_parts)

    def get(self, key: str) -> Optional[Any]:
        """
        Проверяет наличие результата в кеше и его актуальность.
        """
        entry = self.cache.get(key)
        if entry is None:
            return None
        
        if datetime.now() - entry.timestamp > self.default_ttl:
            del self.cache[key]
            return None
            
        return entry.result

    def set(self, key: str, value: Any):
        """
        Сохраняет результат в кеш.
        """
        self.cache[key] = CacheEntry(result=value, timestamp=datetime.now())

    def clear_expired(self):
        """
        Очищает кеш от устаревших записей.
        """
        now = datetime.now()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now - entry.timestamp > self.default_ttl
        ]
        for key in expired_keys:
            del self.cache[key]

    
# Создаем экземпляр кеша
llm_cache = InMemoryCache(default_ttl=settings.CACHE_TTL)
