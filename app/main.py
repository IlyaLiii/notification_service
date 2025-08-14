import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api import api_router
from config import settings
from database import Base, engine

# Создаем приложение FastAPI
app = FastAPI(
    title=settings.project_name,
    description="Система многоканальных уведомлений с поддержкой Email, SMS и Telegram",
    version="1.0.0",
    openapi_url=f"{settings.api_v1_str}/openapi.json",
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем API роутер
app.include_router(api_router, prefix=settings.api_v1_str)


# Корневой endpoint
@app.get("/")
async def root():
    return {
        "message": "Notification System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "notification-system"}


# Обработчик ошибок
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Global exception handler: {exc}")
    return HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    # Настройка логирования
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Создаем таблицы в базе данных
    # try:
    #     Base.metadata.create_all(bind=engine)
    #     logger.info("Database tables created successfully")
    # except Exception as e:
    #     logger.error(f"Error creating database tables: {e}")

    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=settings.debug)
