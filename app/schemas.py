from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr

from models import ChannelType, NotificationStatus


# User schemas
class UserBase(BaseModel):
    email: EmailStr
    phone: Optional[str] = None
    telegram_id: Optional[str] = None
    username: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    telegram_id: Optional[str] = None
    username: Optional[str] = None
    is_active: Optional[bool] = None


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Template schemas
class TemplateBase(BaseModel):
    name: str
    description: Optional[str] = None
    subject: Optional[str] = None
    content: str
    channel_type: ChannelType


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    subject: Optional[str] = None
    content: Optional[str] = None
    channel_type: Optional[ChannelType] = None
    is_active: Optional[bool] = None


class Template(TemplateBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Subscription schemas
class SubscriptionBase(BaseModel):
    notification_type: str
    channel_type: ChannelType
    priority: int = 1


class SubscriptionCreate(SubscriptionBase):
    user_id: int


class SubscriptionUpdate(BaseModel):
    notification_type: Optional[str] = None
    channel_type: Optional[ChannelType] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None


class Subscription(SubscriptionBase):
    id: int
    user_id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Notification schemas
class NotificationBase(BaseModel):
    user_id: int
    template_id: Optional[int] = None
    channel_type: ChannelType
    subject: Optional[str] = None
    content: str


class NotificationCreate(NotificationBase):
    pass


class NotificationUpdate(BaseModel):
    status: Optional[NotificationStatus] = None
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: Optional[int] = None


class Notification(NotificationBase):
    id: int
    status: NotificationStatus
    sent_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None
    error_message: Optional[str] = None
    retry_count: int
    max_retries: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Delivery attempt schemas
class DeliveryAttemptBase(BaseModel):
    notification_id: int
    channel_type: ChannelType
    status: NotificationStatus
    attempt_number: int
    error_message: Optional[str] = None


class DeliveryAttemptCreate(DeliveryAttemptBase):
    pass


class DeliveryAttempt(DeliveryAttemptBase):
    id: int
    sent_at: datetime

    class Config:
        from_attributes = True


# Notification request schemas
class NotificationRequest(BaseModel):
    user_id: int
    template_name: str
    notification_type: str
    data: Optional[dict] = None


class NotificationResponse(BaseModel):
    notification_id: int
    status: str
    message: str


# User with subscriptions
class UserWithSubscriptions(User):
    subscriptions: List[Subscription] = []

    class Config:
        from_attributes = True


# Notification with delivery attempts
class NotificationWithDeliveryAttempts(Notification):
    delivery_attempts: List[DeliveryAttempt] = []

    class Config:
        from_attributes = True
