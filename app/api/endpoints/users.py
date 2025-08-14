from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import User as UserSchema
from schemas import UserCreate, UserUpdate, UserWithSubscriptions
from services.notification_service import NotificationService

router = APIRouter()
notification_service = NotificationService()


@router.post("/", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Создает нового пользователя
    """
    # Проверяем, существует ли пользователь с таким email
    db_user = db.query(User).filter(User.email == user.email).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists",
        )

    # Создаем пользователя
    db_user = User(**user.dict())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


@router.get("/", response_model=List[UserSchema])
def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Получает список пользователей
    """
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserWithSubscriptions)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Получает пользователя по ID с подписками
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=UserSchema)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """
    Обновляет пользователя
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Обновляем только переданные поля
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_user, field, value)

    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Удаляет пользователя
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    db.delete(db_user)
    db.commit()
    return None


@router.post("/{user_id}/test-notification")
def test_notification(user_id: int, db: Session = Depends(get_db)):
    """
    Отправляет тестовое уведомление пользователю
    """
    from schemas import NotificationRequest

    # Создаем тестовый запрос
    test_request = NotificationRequest(
        user_id=user_id, template_name="test_notification", notification_type="test"
    )

    # Отправляем уведомление
    result = notification_service.send_notification(db, test_request)

    if result["success"]:
        return {
            "message": "Test notification sent successfully",
            "notification_id": result["notification_id"],
            "channel_used": result["channel_used"],
        }
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"]
        )
