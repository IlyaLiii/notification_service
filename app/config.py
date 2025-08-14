from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://postgres:password@localhost/notification_db"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # Email settings
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""

    # Telegram settings
    telegram_bot_token: str = ""

    # SMS settings
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""

    # Security
    secret_key: str = "your-secret-key-here"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # App settings
    debug: bool = True
    api_v1_str: str = "/api/v1"
    project_name: str = "Notification System"

    class Config:
        env_file = ".env"


settings = Settings()
