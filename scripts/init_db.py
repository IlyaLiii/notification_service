#!/usr/bin/env python3
"""
Скрипт для инициализации базы данных с тестовыми данными
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, User, NotificationTemplate, UserSubscription
from app.models import ChannelType
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def init_db():
    """Инициализирует базу данных с тестовыми данными"""
    try:
        # Создаем таблицы
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Создаем сессию
        db = SessionLocal()
        
        # Проверяем, есть ли уже данные
        if db.query(User).count() > 0:
            logger.info("Database already contains data, skipping initialization")
            return
        
        # Создаем тестовых пользователей
        users = [
            User(
                email="user1@example.com",
                phone="+1234567890",
                telegram_id="123456789",
                username="user1"
            ),
            User(
                email="user2@example.com",
                phone="+0987654321",
                telegram_id="987654321",
                username="user2"
            ),
            User(
                email="user3@example.com",
                phone="+1122334455",
                telegram_id="112233445",
                username="user3"
            )
        ]
        
        for user in users:
            db.add(user)
        db.commit()
        logger.info(f"Created {len(users)} test users")
        
        # Создаем шаблоны уведомлений
        templates = [
            NotificationTemplate(
                name="welcome_email",
                description="Приветственное email письмо",
                subject="Добро пожаловать!",
                content="Здравствуйте, {name}! Добро пожаловать в нашу систему уведомлений.",
                channel_type=ChannelType.EMAIL
            ),
            NotificationTemplate(
                name="welcome_sms",
                description="Приветственное SMS сообщение",
                content="Добро пожаловать, {name}! Ваш аккаунт успешно создан.",
                channel_type=ChannelType.SMS
            ),
            NotificationTemplate(
                name="welcome_telegram",
                description="Приветственное Telegram сообщение",
                content="🎉 Добро пожаловать, {name}! Ваш аккаунт успешно создан.",
                channel_type=ChannelType.TELEGRAM
            ),
            NotificationTemplate(
                name="security_alert",
                description="Уведомление о безопасности",
                subject="Предупреждение безопасности",
                content="Внимание! Обнаружена подозрительная активность в вашем аккаунте {account_id}.",
                channel_type=ChannelType.EMAIL
            ),
            NotificationTemplate(
                name="order_confirmation",
                description="Подтверждение заказа",
                subject="Заказ подтвержден",
                content="Ваш заказ #{order_id} на сумму {amount} руб. подтвержден и будет доставлен {delivery_date}.",
                channel_type=ChannelType.EMAIL
            )
        ]
        
        for template in templates:
            db.add(template)
        db.commit()
        logger.info(f"Created {len(templates)} notification templates")
        
        # Создаем подписки пользователей
        subscriptions = []
        
        # Пользователь 1: Email (приоритет 1), SMS (приоритет 2), Telegram (приоритет 3)
        subscriptions.extend([
            UserSubscription(
                user_id=1,
                notification_type="welcome",
                channel_type=ChannelType.EMAIL,
                priority=1
            ),
            UserSubscription(
                user_id=1,
                notification_type="welcome",
                channel_type=ChannelType.SMS,
                priority=2
            ),
            UserSubscription(
                user_id=1,
                notification_type="welcome",
                channel_type=ChannelType.TELEGRAM,
                priority=3
            ),
            UserSubscription(
                user_id=1,
                notification_type="security",
                channel_type=ChannelType.EMAIL,
                priority=1
            ),
            UserSubscription(
                user_id=1,
                notification_type="orders",
                channel_type=ChannelType.EMAIL,
                priority=1
            )
        ])
        
        # Пользователь 2: SMS (приоритет 1), Email (приоритет 2)
        subscriptions.extend([
            UserSubscription(
                user_id=2,
                notification_type="welcome",
                channel_type=ChannelType.SMS,
                priority=1
            ),
            UserSubscription(
                user_id=2,
                notification_type="welcome",
                channel_type=ChannelType.EMAIL,
                priority=2
            ),
            UserSubscription(
                user_id=2,
                notification_type="security",
                channel_type=ChannelType.SMS,
                priority=1
            )
        ])
        
        # Пользователь 3: Telegram (приоритет 1), Email (приоритет 2)
        subscriptions.extend([
            UserSubscription(
                user_id=3,
                notification_type="welcome",
                channel_type=ChannelType.TELEGRAM,
                priority=1
            ),
            UserSubscription(
                user_id=3,
                notification_type="welcome",
                channel_type=ChannelType.EMAIL,
                priority=2
            ),
            UserSubscription(
                user_id=3,
                notification_type="orders",
                channel_type=ChannelType.TELEGRAM,
                priority=1
            )
        ])
        
        for subscription in subscriptions:
            db.add(subscription)
        db.commit()
        logger.info(f"Created {len(subscriptions)} user subscriptions")
        
        logger.info("Database initialization completed successfully!")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        raise
    # finally:
    #     db.close()


if __name__ == "__main__":
    init_db()
