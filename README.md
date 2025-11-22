# Basic Video Analysis Service

Сервис на FastAPI, который принимает видео, определяет наличие движения с помощью OpenCV, сохраняет результаты в PostgreSQL и отдаёт метрики Prometheus. Проект предназначен для быстрой проверки детекции движения и демонстрирует типовой стек для асинхронных приложений.

## Возможности
- Загрузка и анализ видео через HTTP (`/api/analyze`).
- Простая детекция движения (OpenCV + гауссовое сглаживание и сравнение кадров).
- Сохранение результатов в PostgreSQL через SQLAlchemy.
- Метрики Prometheus (`/api/metrics`) для мониторинга количества обработок и времени выполнения.
- Готовый Docker Compose для локального развёртывания вместе с Adminer.

## Стек
- Python 3.12, FastAPI, Uvicorn
- PostgreSQL 16 (asyncpg) + SQLAlchemy + Alembic
- OpenCV
- Prometheus client
- Docker / Docker Compose

## Быстрый запуск сервиса
### Вариант 1: Docker Compose
1. Скопируйте пример окружения и при необходимости поправьте значения:
   ```bash
   cp fastapi_app/.env.example fastapi_app/.env
   ```
2. Поднимите сервисы (FastAPI, PostgreSQL, Adminer):
   ```bash
   docker-compose up --build
   ```
3. После применения миграций сервис будет доступен на `http://localhost:8000`:
   - API: `http://localhost:8000/api`
   - Swagger UI: `http://localhost:8000/api/docs`
   - Adminer: `http://localhost:8080` (сервер `pg`, пользователь/пароль см. в `docker-compose.yaml`)

## Локальный запуск без Docker
Требования: Python 3.12, PostgreSQL, установленные системные зависимости для OpenCV (`libgl1`, `libglib2.0-0`).

1. Создайте виртуальное окружение и установите зависимости:
   ```bash
   poetry install
   ```
2. Подготовьте базу данных и переменные окружения:
   ```bash
   cp fastapi_app/.env.example fastapi_app/.env
   # обновите FASTAPI_CONFIG__DB__URL под вашу БД
   ```
3. Примените миграции и запустите приложение:
   ```bash
   cd fastapi_app
   alembic upgrade head
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

Приложение будет доступно по адресу `http://localhost:8000/api`.

## Работа с миграциями
- Создать новую миграцию: `alembic revision --autogenerate -m "message"`
- Применить миграции: `alembic upgrade head`
- Откатить миграции: `alembic downgrade -1`

## Как проверить работу API
1. Убедитесь, что приложение поднято (Docker Compose или локальный запуск) и доступно по `http://localhost:8000`.
2. Откройте Swagger UI для быстрой проверки и отправки запросов из браузера: `http://localhost:8000/api/docs`.
3. Отправьте запрос на анализ видео:
   - **cURL** (вместо `/path/to/video.mp4` подставьте свой файл):
     ```bash
     curl -X POST \
       -F "file=@/path/to/video.mp4" \
       http://localhost:8000/api/analyze
     ```
   - **Postman**:
     1. Создайте запрос `POST http://localhost:8000/api/analyze`.
     2. Перейдите на вкладку **Body → form-data** и добавьте поле `file` с типом **File**, выбрав видеофайл.
     3. Отправьте запрос и убедитесь, что в ответе есть флаги `movement_detected` и `processing_time_seconds`.
4. Проверьте метрики Prometheus по адресу `http://localhost:8000/api/metrics` — счётчики успешных/ошибочных обработок и гистограмма времени обработки.

## API
### Анализ видео — `POST /api/analyze`
- Формат: multipart/form-data, поле `file` — видеофайл.
- Пример ответа:
  ```json
  {
    "id": 1,
    "filename": "video.mp4",
    "movement_detected": true,
    "processing_time_seconds": 0.42,
    "created_at": "2025-01-01T12:00:00"
  }
  ```

### Метрики — `GET /api/metrics`
Возвращает метрики Prometheus, включая `video_processed_total{status="success|error"}` и гистограмму `video_processing_seconds`.

## Основные переменные окружения
Все параметры можно задать через `.env` или переменные среды с префиксом `FASTAPI_CONFIG__`.
- `FASTAPI_CONFIG__DB__URL` — строка подключения к PostgreSQL (`postgresql+asyncpg://...`).
- `FASTAPI_CONFIG__DB__ECHO` / `FASTAPI_CONFIG__DB__ECHO_POOL` — логирование SQL и пула соединений.
- `FASTAPI_CONFIG__DB__POOL_SIZE`, `FASTAPI_CONFIG__DB__MAX_OVERFLOW` — настройки пула соединений.
- `FASTAPI_CONFIG__LOGGING__*` — уровень логов, пути и файлы (см. `fastapi_app/.env.example`).
- `FASTAPI_CONFIG__CORS__*` — настройки CORS (origins, methods, headers, credentials).

## Структура проекта
```
fastapi_app/
├── api/            # Роуты FastAPI (анализ, метрики)
├── core/           # Конфиг, CORS, логирование, модели БД
├── dependencies/   # DI-хелперы (сессия БД)
├── services/       # Бизнес-логика: анализ видео, метрики
├── middleware/     # Промежуточные слои (логгер запросов)
├── alembic/        # Миграции базы данных
└── main.py         # Точка входа FastAPI
```

## Мониторинг
- Счётчик обработанных видео: `video_processed_total{status="success"}` / `video_processed_total{status="error"}`.
- Время обработки: гистограмма `video_processing_seconds`.
