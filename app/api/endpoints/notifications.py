from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from database import get_db
from models import Notification, NotificationTemplate
from schemas import Notification as NotificationSchema
from schemas import (NotificationRequest, NotificationResponse,
                     NotificationWithDeliveryAttempts)
from services.notification_service import NotificationService

router = APIRouter()
notification_service = NotificationService()


@router.post("/send", response_model=NotificationResponse)
def send_notification(request: NotificationRequest, db: Session = Depends(get_db)):
    """
    Отправляет уведомление пользователю
    """
    result = notification_service.send_notification(db, request)

    if result["success"]:
        return NotificationResponse(
            notification_id=result["notification_id"],
            status="success",
            message=result["message"],
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"]
        )


@router.get("/", response_model=List[NotificationSchema])
def get_notifications(
    user_id: int = None,
    status: str = None,
    channel_type: str = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
):
    """
    Получает список уведомлений с возможностью фильтрации
    """
    query = db.query(Notification)

    if user_id:
        query = query.filter(Notification.user_id == user_id)
    if status:
        query = query.filter(Notification.status == status)
    if channel_type:
        query = query.filter(Notification.channel_type == channel_type)

    notifications = (
        query.order_by(Notification.created_at.desc()
                       ).offset(skip).limit(limit).all()
    )
    return notifications


@router.get("/{notification_id}", response_model=NotificationWithDeliveryAttempts)
def get_notification(notification_id: int, db: Session = Depends(get_db)):
    """
    Получает уведомление по ID с попытками доставки
    """
    notification = (
        db.query(Notification).filter(
            Notification.id == notification_id).first()
    )
    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
        )
    return notification


@router.get("/{notification_id}/status")
def get_notification_status(notification_id: int, db: Session = Depends(get_db)):
    """
    Получает детальный статус уведомления
    """
    status_info = notification_service.get_notification_status(
        db, notification_id)
    if not status_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"
        )
    return status_info


@router.post("/bulk-send")
def bulk_send_notifications(
    requests: List[NotificationRequest], db: Session = Depends(get_db)
):
    """
    Массовая отправка уведомлений
    """
    results = []

    for request in requests:
        try:
            result = notification_service.send_notification(db, request)
            results.append(
                {
                    "user_id": request.user_id,
                    "template_name": request.template_name,
                    "success": result["success"],
                    "notification_id": result.get("notification_id"),
                    "error": result.get("error"),
                    "channel_used": result.get("channel_used"),
                }
            )
        except Exception as e:
            results.append(
                {
                    "user_id": request.user_id,
                    "template_name": request.template_name,
                    "success": False,
                    "error": str(e),
                }
            )

    success_count = sum(1 for r in results if r["success"])
    failure_count = len(results) - success_count

    return {
        "total_requests": len(requests),
        "success_count": success_count,
        "failure_count": failure_count,
        "results": results,
    }


@router.post("/template/{template_name}/send")
def send_notification_by_template(
    template_name: str,
    user_ids: List[int],
    notification_type: str,
    data: dict = {},
    db: Session = Depends(get_db),
):
    """
    Отправляет уведомления по шаблону нескольким пользователям
    """
    # Проверяем, существует ли шаблон
    template = (
        db.query(NotificationTemplate)
        .filter(
            NotificationTemplate.name == template_name,
            NotificationTemplate.is_active == True,
        )
        .first()
    )

    print(template)

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Template not found"
        )

    # Создаем запросы для каждого пользователя
    requests = [
        NotificationRequest(
            user_id=user_id,
            template_name=template_name,
            notification_type=notification_type,
            data=data,
        )
        for user_id in user_ids
    ]
    print(requests)

    # Отправляем уведомления
    results = []
    for request in requests:
        try:
            result = notification_service.send_notification(db, request)
            results.append(
                {
                    "user_id": request.user_id,
                    "success": result["success"],
                    "notification_id": result.get("notification_id"),
                    "error": result.get("error"),
                    "channel_used": result.get("channel_used"),
                }
            )
        except Exception as e:
            results.append(
                {"user_id": request.user_id, "success": False, "error": str(e)}
            )

    success_count = sum(1 for r in results if r["success"])
    failure_count = len(results) - success_count

    print(results)

    return {
        "template_name": template_name,
        "total_users": len(user_ids),
        "success_count": success_count,
        "failure_count": failure_count,
        "results": results,
    }


@router.get("/stats/summary")
def get_notifications_summary(db: Session = Depends(get_db)):
    """
    Получает сводную статистику по уведомлениям
    """
    from sqlalchemy import func

    from app.models import ChannelType, NotificationStatus

    # Общее количество уведомлений
    total_notifications = db.query(func.count(Notification.id)).scalar()

    # Количество по статусам
    status_counts = (
        db.query(Notification.status, func.count(Notification.id))
        .group_by(Notification.status)
        .all()
    )

    # Количество по каналам
    channel_counts = (
        db.query(Notification.channel_type, func.count(Notification.id))
        .group_by(Notification.channel_type)
        .all()
    )

    # Количество за последние 24 часа
    from datetime import datetime, timedelta

    yesterday = datetime.utcnow() - timedelta(days=1)
    recent_notifications = (
        db.query(func.count(Notification.id))
        .filter(Notification.created_at >= yesterday)
        .scalar()
    )

    return {
        "total_notifications": total_notifications,
        "recent_notifications_24h": recent_notifications,
        "status_distribution": {status.value: count for status, count in status_counts},
        "channel_distribution": {
            channel.value: count for channel, count in channel_counts
        },
    }
