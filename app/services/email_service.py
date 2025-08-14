import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from config import settings

logger = logging.getLogger(__name__)


class EmailService:
    def __init__(self):
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password

    async def send_async(
        self, to_email: str, subject: str, content: str, html_content: str = None
    ) -> bool:
        """
        Асинхронная отправка email
        """
        try:
            message = MIMEMultipart("alternative")
            message["From"] = self.smtp_user
            message["To"] = to_email
            message["Subject"] = subject

            # Добавляем текстовую версию
            text_part = MIMEText(content, "plain", "utf-8")
            message.attach(text_part)

            # Добавляем HTML версию, если предоставлена
            if html_content:
                html_part = MIMEText(html_content, "html", "utf-8")
                message.attach(html_part)

            # Отправляем email
            await aiosmtplib.send(
                message,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_user,
                password=self.smtp_password,
                use_tls=True,
            )

            logger.info(f"Email sent successfully to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False

    def send(
        self, to_email: str, subject: str, content: str, html_content: str = None
    ) -> bool:
        """
        Синхронная отправка email (для совместимости)
        """
        import asyncio

        try:
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Если мы уже в event loop, создаем новый
                import concurrent.futures

                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(
                        asyncio.run,
                        self.send_async(to_email, subject,
                                        content, html_content),
                    )
                    return future.result()
            else:
                return asyncio.run(
                    self.send_async(to_email, subject, content, html_content)
                )
        except Exception as e:
            logger.error(f"Error in sync send: {str(e)}")
            return False

    def send_template(
        self, to_email: str, template_name: str, template_data: dict
    ) -> bool:
        """
        Отправка email с использованием шаблона
        """
        # Здесь можно добавить логику для загрузки и рендеринга HTML шаблонов
        subject = template_data.get("subject", "Notification")
        content = template_data.get("content", "")
        html_content = template_data.get("html_content")

        return self.send(to_email, subject, content, html_content)
