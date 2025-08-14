import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)


class TelegramService:
    def __init__(self):
        self.bot_token = settings.telegram_bot_token
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"

    def send(self, to_telegram_id: str, content: str, parse_mode: str = "HTML") -> bool:
        """
        Отправляет сообщение в Telegram
        """
        try:
            if not self.bot_token:
                logger.error("Telegram bot token not configured")
                return False

            url = f"{self.base_url}/sendMessage"

            data = {
                "chat_id": to_telegram_id,
                "text": content,
                "parse_mode": parse_mode,
            }

            # Отправляем сообщение через Telegram Bot API
            with httpx.Client() as client:
                response = client.post(url, json=data)

                if response.status_code == 200:
                    result = response.json()
                    if result.get("ok"):
                        logger.info(
                            f"Telegram message sent successfully to {to_telegram_id}"
                        )
                        return True
                    else:
                        logger.error(
                            f"Telegram API error: {result.get('description')}")
                        return False
                else:
                    logger.error(
                        f"Failed to send Telegram message: {response.text}")
                    return False

        except Exception as e:
            logger.error(
                f"Error sending Telegram message to {to_telegram_id}: {str(e)}"
            )
            return False

    def send_template(
        self, to_telegram_id: str, template_name: str, template_data: dict
    ) -> bool:
        """
        Отправка Telegram сообщения с использованием шаблона
        """
        content = template_data.get("content", "")
        return self.send(to_telegram_id, content)

    def get_bot_info(self) -> dict:
        """
        Получает информацию о боте
        """
        try:
            if not self.bot_token:
                return {"error": "Bot token not configured"}

            url = f"{self.base_url}/getMe"

            with httpx.Client() as client:
                response = client.get(url)

                if response.status_code == 200:
                    result = response.json()
                    if result.get("ok"):
                        return result.get("result", {})
                    else:
                        return {"error": result.get("description")}
                else:
                    return {"error": f"HTTP {response.status_code}"}

        except Exception as e:
            return {"error": str(e)}

    def validate_telegram_id(self, telegram_id: str) -> bool:
        """
        Простая валидация Telegram ID
        """
        try:
            # Telegram ID должен быть числом
            int(telegram_id)
            return True
        except ValueError:
            return False
