from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import User, UserSubscription
from schemas import Subscription as SubscriptionSchema
from schemas import SubscriptionCreate, SubscriptionUpdate

router = APIRouter()


@router.post(
    "/", response_model=SubscriptionSchema, status_code=status.HTTP_201_CREATED
)
def create_subscription(
    subscription: SubscriptionCreate, db: Session = Depends(get_db)
):
    """
    Создает новую подписку пользователя
    """
    # Проверяем, существует ли пользователь
    user = db.query(User).filter(User.id == subscription.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    # Проверяем, не существует ли уже такая подписка
    existing_subscription = (
        db.query(UserSubscription)
        .filter(
            UserSubscription.user_id == subscription.user_id,
            UserSubscription.notification_type == subscription.notification_type,
            UserSubscription.channel_type == subscription.channel_type,
        )
        .first()
    )

    if existing_subscription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subscription already exists for this user, notification type and channel",
        )

    # Создаем подписку
    db_subscription = UserSubscription(**subscription.dict())
    db.add(db_subscription)
    db.commit()
    db.refresh(db_subscription)

    return db_subscription


@router.get("/", response_model=List[SubscriptionSchema])
def get_subscriptions(
    user_id: int = None,
    notification_type: str = None,
    channel_type: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Получает список подписок с возможностью фильтрации
    """
    query = db.query(UserSubscription)

    if user_id:
        query = query.filter(UserSubscription.user_id == user_id)
    if notification_type:
        query = query.filter(
            UserSubscription.notification_type == notification_type)
    if channel_type:
        query = query.filter(UserSubscription.channel_type == channel_type)

    subscriptions = query.offset(skip).limit(limit).all()
    return subscriptions


@router.get("/user/{user_id}", response_model=List[SubscriptionSchema])
def get_user_subscriptions(user_id: int, db: Session = Depends(get_db)):
    """
    Получает все подписки конкретного пользователя
    """
    # Проверяем, существует ли пользователь
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    subscriptions = (
        db.query(UserSubscription)
        .filter(UserSubscription.user_id == user_id)
        .order_by(UserSubscription.priority)
        .all()
    )

    return subscriptions


@router.get("/{subscription_id}", response_model=SubscriptionSchema)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """
    Получает подписку по ID
    """
    subscription = (
        db.query(UserSubscription)
        .filter(UserSubscription.id == subscription_id)
        .first()
    )
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found"
        )
    return subscription


@router.put("/{subscription_id}", response_model=SubscriptionSchema)
def update_subscription(
    subscription_id: int,
    subscription_update: SubscriptionUpdate,
    db: Session = Depends(get_db),
):
    """
    Обновляет подписку
    """
    db_subscription = (
        db.query(UserSubscription)
        .filter(UserSubscription.id == subscription_id)
        .first()
    )
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found"
        )

    # Обновляем только переданные поля
    update_data = subscription_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_subscription, field, value)

    db.commit()
    db.refresh(db_subscription)
    return db_subscription


@router.delete("/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """
    Удаляет подписку
    """
    db_subscription = (
        db.query(UserSubscription)
        .filter(UserSubscription.id == subscription_id)
        .first()
    )
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found"
        )

    db.delete(db_subscription)
    db.commit()
    return None


@router.post("/{subscription_id}/toggle")
def toggle_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """
    Переключает статус активности подписки
    """
    db_subscription = (
        db.query(UserSubscription)
        .filter(UserSubscription.id == subscription_id)
        .first()
    )
    if not db_subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subscription not found"
        )

    # Переключаем статус
    db_subscription.is_active = not db_subscription.is_active
    db.commit()
    db.refresh(db_subscription)

    return {
        "subscription_id": db_subscription.id,
        "is_active": db_subscription.is_active,
        "message": f"Subscription {'activated' if db_subscription.is_active else 'deactivated'}",
    }


@router.post("/user/{user_id}/bulk-update")
def bulk_update_subscriptions(
    user_id: int, updates: List[dict], db: Session = Depends(get_db)
):
    """
    Массовое обновление подписок пользователя
    """
    # Проверяем, существует ли пользователь
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )

    updated_count = 0
    errors = []

    for update in updates:
        try:
            subscription_id = update.get("subscription_id")
            if not subscription_id:
                errors.append(
                    {"error": "Missing subscription_id", "data": update})
                continue

            subscription = (
                db.query(UserSubscription)
                .filter(
                    UserSubscription.id == subscription_id,
                    UserSubscription.user_id == user_id,
                )
                .first()
            )

            if not subscription:
                errors.append(
                    {
                        "error": f"Subscription {subscription_id} not found",
                        "data": update,
                    }
                )
                continue

            # Обновляем поля
            for field, value in update.items():
                if field != "subscription_id" and hasattr(subscription, field):
                    setattr(subscription, field, value)

            updated_count += 1

        except Exception as e:
            errors.append({"error": str(e), "data": update})

    db.commit()

    return {
        "updated_count": updated_count,
        "errors": errors,
        "message": f"Successfully updated {updated_count} subscriptions",
    }
