from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import logging
import logging.config
import json
from config.settings import settings


# Настройка логирования
LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "default": {
            "format": settings.LOG_FORMAT
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "level": "DEBUG",
            "formatter": "default",
            "stream": "ext://sys.stdout"
        },
    },
    "loggers": {
        "": {  # root logger
            "level": settings.LOG_LEVEL,
            "handlers": ["console"]
        }
    }
}

def setup_logging():
    logging.config.dictConfig(LOGGING_CONFIG)


setup_logging()


app = FastAPI(title=settings.PROJECT_NAME)


@app.on_event("startup")
async def startup_event():
    logger = logging.getLogger(__name__)
    logger.info("Application startup", extra={"event": "startup"})



@app.on_event("shutdown")
async def shutdown_event():
    logger = logging.getLogger(__name__)
    logger.info("Application shutdown", extra={"event": "shutdown"})


@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger = logging.getLogger(__name__)
    
    # Логируем запрос
    logger.info("Incoming request", extra={
        "event": "request_start",
        "method": request.method,
        "url": str(request.url),
        "client_host": request.client.host
    })
    
    response = await call_next(request)
    
    # Логируем ответ
    logger.info("Outgoing response", extra={
        "event": "request_complete",
        "status_code": response.status_code
    })
    
    return response

# Импорт и включение роутов
from api.routes import router as api_router
app.include_router(api_router, prefix=settings.API_PREFIX)


# Глобальный обработчик ошибок
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    logger = logging.getLogger(__name__)
    logger.error("HTTP error", extra={
        "event": "http_error",
        "status_code": exc.status_code,
        "detail": exc.detail,
        "url": str(request.url)
    })
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail}
    )



@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger = logging.getLogger(__name__)
    logger.error("Unhandled error", extra={
        "event": "unhandled_error",
        "error": str(exc),
        "error_type": type(exc).__name__,
        "url": str(request.url)
    })
    return JSONResponse(
        status_code=500,
        content={"error": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
