from typing import Dict, Any

def process_request(query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Обработка бизнес-логики запроса.
    Валидация, преобразование и подготовка данных для LLM.
    """
    # Простая валидация
    if not query or not query.strip():
        raise ValueError("Query must not be empty or whitespace")
    
    # Пример обогащения контекста
    processed_data = {
        "original_query": query.strip(),
        "context": context or {},
        "metadata": {
            "processed": True,
            "version": "1.0"
        }
    }
    
    # Здесь может быть сложная логика: обращение к БД, внешним API и т.д.
    
    return processed_data
