from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter()



class RequestData(BaseModel):
    query: str
    context: dict = None

@router.post("/process")
async def process_request_endpoint(request_data: RequestData):
    try:
        # Валидация входных данных
        if not request_data.query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Передача данных в слой бизнес-логики
        result = process_request(request_data.query, request_data.context)
        
        # Генерация ответа через LLM
        final_response = generate_response(result)

        return {"response": final_response}

    
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")
