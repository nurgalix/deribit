# Deribit Price Tracker

Микросервис для отслеживания индексных цен (BTC/USD, ETH/USD) с криптобиржи Deribit.
Приложение автоматически собирает данные каждую минуту, сохраняет их в базу данных и предоставляет API для просмотра истории и текущих котировок.

## Функционал

1.  **Сбор данных:** Фоновый воркер (Celery) каждую минуту запрашивает актуальную цену (Index Price) с API Deribit.
2.  **Хранение:** Данные сохраняются в PostgreSQL (тикер, цена, timestamp).
3.  **API:** REST API на базе FastAPI предоставляет методы для:
    * Получения всех сохраненных данных по валюте.
    * Получения последней актуальной цены.
    * Фильтрации данных по временному диапазону.
4. **Есть тесты для проверки эндпойнтов**


## Технический стек

* **Язык:** Python 3.10
* **Web Framework:** FastAPI
* **Database:** PostgreSQL 15
* **ORM:** SQLAlchemy (Async + Sync engines)
* **Async Client:** Aiohttp
* **Task Queue:** Celery + Redis
* **Deployment:** Docker & Docker Compose

---

## Запуск проекта

Проект полностью докеризирован. Для запуска вам понадобится только [Docker](https://www.docker.com/) и [Docker Compose](https://docs.docker.com/compose/).

### 1. Клонирование репозитория

git clone https://gitlab.com/nuraly.nurgali-group/deribit-price-tracker.git
cd deribit-price-tracker


2. Настройка окружения

Создайте файл .env в корне проекта. Вы можете скопировать пример ниже:

# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=deribit_db
DB_HOST=db
DB_PORT=5432

# Redis
REDIS_URL=redis://redis:6379/0

# External API
DERIBIT_URL=[https://www.deribit.com/api/v2](https://www.deribit.com/api/v2


3. Запуск

Выполните одну команду, чтобы поднять базу данных, Redis, API и Worker:

docker-compose up --build
После успешного запуска API будет доступно по адресу: http://localhost:8000


http://localhost:8000/docs

Design Decisions
В ходе выполнения задания были приняты следующие архитектурные решения:

1. Чистая архитектура и структура проекта

Проект разделен на логические модули:

app/client.py: Инкапсулирует логику общения с внешним API (Deribit). Использует aiohttp для асинхронных запросов.

app/tasks.py: Содержит логику фоновых задач (Celery).

app/models.py & app/schemas.py: Разделяют модели БД (SQLAlchemy) и схемы валидации данных (Pydantic).

2. Гибридный подход к работе с БД (Async + Sync)

Использованы два движка SQLAlchemy:

Асинхронный (asyncpg) для FastAPI: Чтобы не блокировать Event Loop при обработке HTTP-запросов и выдерживать высокую нагрузку.

Синхронный (psycopg2) для Celery: Так как Celery работает в синхронном режиме (prefork pool), использование синхронного драйвера является более надежным и простым решением, исключающим конфликты event loop'ов.

4. Docker Compose
Для выполнения требования "развернуть в двух контейнерах" была выбрана оркестрация через Docker Compose. Фактически используется 4 сервиса (db, redis, web, worker)