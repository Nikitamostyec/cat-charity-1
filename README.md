# QRKot - Благотворительный фонд поддержки котиков

## О проекте

QRKot - это бэкенд-приложение для благотворительного фонда, который помогает котикам. Фонд собирает пожертвования на различные цели: корм, медицинское обслуживание, строительство приютов и другую помощь кошачьей популяции.

### Как это работает

1. Фонд создаёт целевые проекты - сбор средств на конкретную задачу
2. Пользователи делают пожертвования - можно отправить любую сумму с комментарием
3. Система автоматически распределяет средства - пожертвования инвестируются в самый старый открытый проект
4. При переполнении - если пожертвование больше, чем нужно текущему проекту, остаток переходит к следующему проекту
5. Свободные средства ждут - если нет открытых проектов, деньги хранятся до создания нового

## Особенности

- Автоматическое инвестирование - средства распределяются без участия человека
- Каскадное наполнение - один донат может закрыть несколько проектов
- Полная прозрачность - все проекты и пожертвования доступны для просмотра
- Асинхронная работа - высокая производительность благодаря async/await
- Swagger документация - интерактивная документация API

## Технологии

- FastAPI - современный веб-фреймворк
- SQLAlchemy 2.0 - асинхронная ORM
- SQLite - легковесная база данных
- Alembic - миграции базы данных
- Pydantic - валидация данных
- Uvicorn - ASGI сервер

## Установка и запуск

### 1. Клонирование репозитория

bash
git clone https://github.com/your-username/cat-charity.git
cd cat-charity

2. Создание виртуального окружения

bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate

3. Установка зависимостей

bash
pip install -r requirements.txt

4. Настройка переменных окружения

Создайте файл .env в корне проекта:

env
APP_TITLE=QRKot
DATABASE_URL=sqlite+aiosqlite:///./fastapi.db

5. Применение миграций

bash
alembic upgrade head

6. Запуск приложения

bash
uvicorn app.main:app --reload --port 8000

7. Открыть документацию

Перейдите по адресу: http://localhost:8000/docs

API Эндпоинты

Проекты (/charity_project)

Метод Эндпоинт Описание
POST /charity_project/ Создать новый проект
GET /charity_project/ Получить список всех проектов
PATCH /charity_project/{id} Редактировать проект
DELETE /charity_project/{id} Удалить проект

Пожертвования (/donation)

Метод Эндпоинт Описание
POST /donation/ Сделать пожертвование
GET /donation/ Получить список пожертвований

Примеры запросов

Создание проекта

bash
curl -X POST "http://localhost:8000/charity_project/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Корм для бездомных котиков",
    "description": "Сбор средств на покупку корма для 50 котиков",
    "full_amount": 50000
  }'

Создание пожертвования

bash
curl -X POST "http://localhost:8000/donation/" \
  -H "Content-Type: application/json" \
  -d '{
    "full_amount": 10000,
    "comment": "На корм котикам"
  }'

Модели данных

CharityProject (Целевой проект)

Поле Тип Описание
id Integer Уникальный идентификатор
name String(100) Название проекта (уникальное)
description Text Описание проекта
full_amount Integer Требуемая сумма
invested_amount Integer Собранная сумма
fully_invested Boolean Закрыт ли проект
create_date DateTime Дата создания
close_date DateTime Дата закрытия

Donation (Пожертвование)

Поле Тип Описание
id Integer Уникальный идентификатор
comment String Комментарий к пожертвованию
full_amount Integer Сумма пожертвования
invested_amount Integer Распределённая сумма
fully_invested Boolean Все ли средства распределены
create_date DateTime Дата создания
close_date DateTime Дата полного распределения

### Тестирование

Запуск всех тестов

bash
pytest -v

Запуск с покрытием

bash
pytest --cov=app --cov-report=html

Запуск конкретного теста

bash
pytest tests/test_charity_project.py -v
`

## Структура проекта

cat-charity/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   ├── charity_project.py
│   │   │   └── donation.py
│   │   └── deps.py
│   ├── core/
│   │   ├── config.py
│   │   └── db.py
│   ├── models/
│   │   ├── base.py
│   │   ├── charity_project.py
│   │   └── donation.py
│   ├── schemas/
│   │   ├── charity_project.py
│   │   └── donation.py
│   ├── services/
│   │   └── investment.py
│   └── main.py
├── alembic/
├── tests/
├── requirements.txt
└── README.md

## Автор
Учебное задания от Я.Практикума выполнил - Мостынец Никита Вительевич

