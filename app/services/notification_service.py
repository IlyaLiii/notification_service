import logging
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from models import (ChannelType, DeliveryAttempt, Notification,
                    NotificationStatus, NotificationTemplate, User,
                    UserSubscription)
from schemas import NotificationRequest
from services.email_service import EmailService
from services.sms_service import SMSService
from services.telegram_service import TelegramService

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self):
        self.email_service = EmailService()
        self.sms_service = SMSService()
        self.telegram_service = TelegramService()

    def send_notification(
        self, db: Session, request: NotificationRequest
    ) -> Dict[str, Any]:
        """
        Отправляет уведомление пользователю с fallback на резервные каналы
        """
        try:
            # Получаем пользователя
            user = db.query(User).filter(User.id == request.user_id).first()
            if not user:
                return {"success": False, "error": "User not found"}

            # Получаем активные подписки пользователя, отсортированные по приоритету
            subscriptions = (
                db.query(UserSubscription)
                .filter(
                    UserSubscription.user_id == request.user_id,
                    UserSubscription.notification_type == request.notification_type,
                    UserSubscription.is_active == True,
                )
                .order_by(UserSubscription.priority)
                .all()
            )

            if not subscriptions:
                return {"success": False, "error": "No active subscriptions found"}

            # Получаем шаблон
            template = (
                db.query(NotificationTemplate)
                .filter(
                    NotificationTemplate.name == request.template_name,
                    NotificationTemplate.is_active == True,
                )
                .first()
            )

            if not template:
                return {"success": False, "error": "Template not found"}

            # Создаем уведомление
            notification = Notification(
                user_id=request.user_id,
                template_id=template.id,
                channel_type=subscriptions[0].channel_type,  # Основной канал
                subject=template.subject,
                content=self._render_template(
                    template.content, request.data or {}),
            )
            db.add(notification)
            db.commit()
            db.refresh(notification)

            # Пытаемся отправить по каждому каналу в порядке приоритета
            for subscription in subscriptions:
                success = self._send_via_channel(
                    db, notification, subscription, user, template, request.data or {}
                )
                if success:
                    return {
                        "success": True,
                        "notification_id": notification.id,
                        "channel_used": subscription.channel_type.value,
                        "message": "Notification sent successfully",
                    }

            # Если все каналы не сработали
            notification.status = NotificationStatus.FAILED
            notification.error_message = "All delivery channels failed"
            db.commit()

            return {
                "success": False,
                "notification_id": notification.id,
                "error": "All delivery channels failed",
            }

        except Exception as e:
            logger.error(f"Error sending notification: {str(e)}")
            return {"success": False, "error": str(e)}

    def _send_via_channel(
        self,
        db: Session,
        notification: Notification,
        subscription: UserSubscription,
        user: User,
        template: NotificationTemplate,
        data: Dict[str, Any],
    ) -> bool:
        """
        Отправляет уведомление через конкретный канал
        """
        try:
            # Создаем попытку доставки
            delivery_attempt = DeliveryAttempt(
                notification_id=notification.id,
                channel_type=subscription.channel_type,
                status=NotificationStatus.PENDING,
                attempt_number=1,
            )
            db.add(delivery_attempt)
            db.commit()

            # Отправляем через соответствующий сервис
            if subscription.channel_type == ChannelType.EMAIL:
                success = self.email_service.send(
                    to_email=user.email,
                    subject=template.subject or "Notification",
                    content=self._render_template(template.content, data),
                )
            elif subscription.channel_type == ChannelType.SMS:
                if not user.phone:
                    delivery_attempt.status = NotificationStatus.FAILED
                    delivery_attempt.error_message = "User phone not provided"
                    db.commit()
                    return False
                success = self.sms_service.send(
                    to_phone=user.phone,
                    content=self._render_template(template.content, data),
                )
            elif subscription.channel_type == ChannelType.TELEGRAM:
                if not user.telegram_id:
                    delivery_attempt.status = NotificationStatus.FAILED
                    delivery_attempt.error_message = "User telegram_id not provided"
                    db.commit()
                    return False
                success = self.telegram_service.send(
                    to_telegram_id=user.telegram_id,
                    content=self._render_template(template.content, data),
                )
            else:
                delivery_attempt.status = NotificationStatus.ERROR
                delivery_attempt.error_message = (
                    f"Unknown channel type: {subscription.channel_type}"
                )
                db.commit()
                return False

            # Обновляем статус попытки доставки
            if success:
                delivery_attempt.status = NotificationStatus.SENT
                notification.status = NotificationStatus.SENT
                notification.sent_at = delivery_attempt.sent_at
            else:
                delivery_attempt.status = NotificationStatus.FAILED
                delivery_attempt.error_message = "Delivery failed"

            db.commit()
            return success

        except Exception as e:
            logger.error(
                f"Error sending via {subscription.channel_type}: {str(e)}")
            delivery_attempt.status = NotificationStatus.ERROR
            delivery_attempt.error_message = str(e)
            db.commit()
            return False

    def _render_template(self, template_content: str, data: Dict[str, Any]) -> str:
        """
        Рендерит шаблон с подстановкой данных
        """
        try:
            return template_content.format(**data)
        except KeyError as e:
            logger.warning(f"Template variable not found: {e}")
            return template_content

    def get_notification_status(
        self, db: Session, notification_id: int
    ) -> Optional[Dict[str, Any]]:
        """
        Получает статус уведомления с попытками доставки
        """
        notification = (
            db.query(Notification).filter(
                Notification.id == notification_id).first()
        )
        if not notification:
            return None

        delivery_attempts = (
            db.query(DeliveryAttempt)
            .filter(DeliveryAttempt.notification_id == notification_id)
            .all()
        )

        return {
            "id": notification.id,
            "status": notification.status.value,
            "channel_type": notification.channel_type.value,
            "sent_at": notification.sent_at,
            "delivered_at": notification.delivered_at,
            "error_message": notification.error_message,
            "retry_count": notification.retry_count,
            "delivery_attempts": [
                {
                    "channel_type": attempt.channel_type.value,
                    "status": attempt.status.value,
                    "attempt_number": attempt.attempt_number,
                    "sent_at": attempt.sent_at,
                    "error_message": attempt.error_message,
                }
                for attempt in delivery_attempts
            ],
        }
