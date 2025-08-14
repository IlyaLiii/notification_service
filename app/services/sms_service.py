import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)


class SMSService:
    def __init__(self):
        self.account_sid = settings.twilio_account_sid
        self.auth_token = settings.twilio_auth_token
        self.from_phone = settings.twilio_phone_number

    def send(self, to_phone: str, content: str) -> bool:
        """
        Отправляет SMS через Twilio API
        """
        try:
            if not all([self.account_sid, self.auth_token, self.from_phone]):
                logger.error("Twilio credentials not configured")
                return False

            # Используем Twilio API для отправки SMS
            url = f"https://api.twilio.com/2010-04-01/Accounts/{self.account_sid}/Messages.json"

            data = {"From": self.from_phone, "To": to_phone, "Body": content}

            # Отправляем запрос к Twilio API
            with httpx.Client() as client:
                response = client.post(
                    url, data=data, auth=(self.account_sid, self.auth_token)
                )

                if response.status_code == 201:
                    logger.info(f"SMS sent successfully to {to_phone}")
                    return True
                else:
                    logger.error(
                        f"Failed to send SMS to {to_phone}: {response.text}")
                    return False

        except Exception as e:
            logger.error(f"Error sending SMS to {to_phone}: {str(e)}")
            return False

    def send_template(
        self, to_phone: str, template_name: str, template_data: dict
    ) -> bool:
        """
        Отправка SMS с использованием шаблона
        """
        content = template_data.get("content", "")
        return self.send(to_phone, content)

    def validate_phone(self, phone: str) -> bool:
        """
        Простая валидация номера телефона
        """
        import re

        # Убираем все нецифровые символы
        clean_phone = re.sub(r"\D", "", phone)
        # Проверяем, что номер содержит от 10 до 15 цифр
        return 10 <= len(clean_phone) <= 15
