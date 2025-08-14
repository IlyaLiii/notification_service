from fastapi import APIRouter

from api.endpoints import notifications, subscriptions, templates, users

api_router = APIRouter()

# Подключаем все endpoints
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(
    templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(
    subscriptions.router, prefix="/subscriptions", tags=["subscriptions"]
)
api_router.include_router(
    notifications.router, prefix="/notifications", tags=["notifications"]
)
