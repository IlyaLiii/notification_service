# Система Многоканальных Уведомлений

Полноценное FastAPI приложение для отправки уведомлений через Email, SMS и Telegram с поддержкой fallback каналов и управления подписками.

## 🚀 Функциональные возможности

### ✅ Многоканальная отправка
- **Email**: Отправка через SMTP (Gmail, Outlook и др.)
- **SMS**: Интеграция с Twilio API
- **Telegram**: Отправка через Telegram Bot API

### ✅ Приоритизация и Fallback
- Настройка приоритета каналов для каждого пользователя
- Автоматический fallback на резервные каналы при неудачной доставке
- Последовательная попытка доставки по всем доступным каналам

### ✅ Управление подписками
- Гибкая настройка типов уведомлений
- Выбор предпочитаемых каналов доставки
- Массовое управление подписками

### ✅ Шаблоны сообщений
- Создание и редактирование шаблонов
- Поддержка переменных в шаблонах
- Предварительный просмотр с данными

### ✅ Отслеживание доставки
- Детальная статистика по каждому уведомлению
- Логирование всех попыток доставки
- Статусы: pending, sent, delivered, failed, error

## 🏗️ Архитектура

```
app/
├── api/                    # API endpoints
│   ├── endpoints/         # Конкретные endpoints
│   └── api.py            # Основной роутер
├── models/                # SQLAlchemy модели
├── schemas/               # Pydantic схемы
├── services/              # Бизнес-логика
│   ├── notification_service.py  # Основной сервис
│   ├── email_service.py         # Email отправка
│   ├── sms_service.py           # SMS отправка
│   └── telegram_service.py      # Telegram отправка
├── database.py            # Настройка БД
├── config.py              # Конфигурация
└── main.py                # Точка входа
```

## 🛠️ Технологии

- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **PostgreSQL** - основная база данных
- **Alembic** - миграции БД
- **Redis** - кэширование и очереди
- **Celery** - асинхронные задачи
- **Pydantic** - валидация данных

## 📦 Установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd notification_project
```

### 2. Создание виртуального окружения
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения
Скопируйте `env_example.txt` в `.env` и заполните необходимые значения:
```bash
cp env_example.txt .env
```

### 5. Настройка базы данных
```bash
# Создайте PostgreSQL базу данных
createdb notification_db

# Инициализируйте схему
python scripts/init_db.py
```

### 6. Запуск приложения
```bash
uvicorn app.main:app --reload
```

Приложение будет доступно по адресу: http://localhost:8000

## 📚 API Endpoints

### Пользователи (`/api/v1/users`)
- `POST /` - Создание пользователя
- `GET /` - Список пользователей
- `GET /{user_id}` - Получение пользователя
- `PUT /{user_id}` - Обновление пользователя
- `DELETE /{user_id}` - Удаление пользователя
- `POST /{user_id}/test-notification` - Тестовое уведомление

### Шаблоны (`/api/v1/templates`)
- `POST /` - Создание шаблона
- `GET /` - Список шаблонов
- `GET /{template_id}` - Получение шаблона
- `PUT /{template_id}` - Обновление шаблона
- `DELETE /{template_id}` - Удаление шаблона
- `POST /{template_id}/preview` - Предварительный просмотр

### Подписки (`/api/v1/subscriptions`)
- `POST /` - Создание подписки
- `GET /` - Список подписок
- `GET /user/{user_id}` - Подписки пользователя
- `PUT /{subscription_id}` - Обновление подписки
- `DELETE /{subscription_id}` - Удаление подписки
- `POST /{subscription_id}/toggle` - Переключение активности
- `POST /user/{user_id}/bulk-update` - Массовое обновление

### Уведомления (`/api/v1/notifications`)
- `POST /send` - Отправка уведомления
- `GET /` - Список уведомлений
- `GET /{notification_id}` - Получение уведомления
- `GET /{notification_id}/status` - Статус доставки
- `POST /bulk-send` - Массовая отправка
- `POST /template/{template_name}/send` - Отправка по шаблону
- `GET /stats/summary` - Статистика

## 🔧 Конфигурация

### Email (SMTP)
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
```

### Telegram
```env
TELEGRAM_BOT_TOKEN=your-bot-token
```

### SMS (Twilio)
```env
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=your-twilio-number
```

### База данных
```env
DATABASE_URL=postgresql://user:password@localhost/notification_db
```

## 📊 Примеры использования

### 1. Создание пользователя
```bash
curl -X POST "http://localhost:8000/api/v1/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "phone": "+1234567890",
    "telegram_id": "123456789",
    "username": "testuser"
  }'
```

### 2. Создание шаблона
```bash
curl -X POST "http://localhost:8000/api/v1/templates/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "welcome_message",
    "description": "Приветственное сообщение",
    "subject": "Добро пожаловать!",
    "content": "Здравствуйте, {name}! Добро пожаловать в систему.",
    "channel_type": "email"
  }'
```

### 3. Настройка подписки
```bash
curl -X POST "http://localhost:8000/api/v1/subscriptions/" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "notification_type": "welcome",
    "channel_type": "email",
    "priority": 1
  }'
```

### 4. Отправка уведомления
```bash
curl -X POST "http://localhost:8000/api/v1/notifications/send" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 1,
    "template_name": "welcome_message",
    "notification_type": "welcome",
    "data": {"name": "Иван"}
  }'
```

## 🧪 Тестирование

### Запуск тестов
```bash
# Установка тестовых зависимостей
pip install pytest pytest-asyncio httpx

# Запуск тестов
pytest
```

### Тестовые данные
Скрипт `scripts/init_db.py` создает тестовых пользователей, шаблоны и подписки для демонстрации функциональности.

## 📈 Мониторинг и логирование

- **Логирование**: Все операции логируются с различными уровнями
- **Метрики**: API для получения статистики по уведомлениям
- **Health Check**: Endpoint `/health` для проверки состояния сервиса

## 🔒 Безопасность

- Валидация всех входных данных через Pydantic
- Защита от SQL-инъекций через SQLAlchemy
- CORS настройки для веб-приложений
- Логирование всех операций для аудита

## 🚀 Развертывание

### Docker
```bash
# Сборка образа
docker build -t notification-system .

# Запуск контейнера
docker run -p 8000:8000 notification-system
```

### Production
- Используйте Gunicorn вместо Uvicorn
- Настройте reverse proxy (Nginx)
- Включите HTTPS
- Настройте мониторинг и алерты

## 🤝 Вклад в проект

1. Fork репозитория
2. Создайте feature branch
3. Внесите изменения
4. Добавьте тесты
5. Создайте Pull Request

## 📄 Лицензия

MIT License

## 🆘 Поддержка

При возникновении проблем:
1. Проверьте логи приложения
2. Убедитесь в корректности конфигурации
3. Создайте Issue с описанием проблемы

---

**Система готова к использованию!** 🎉
