# Guestbook

Гостевая книга на FastAPI и PostgreSQL.
Позволяет добавлять и просматривать сообщения.

Контрольная точка по дисциплине
«Внедрение и поддержка компьютерных систем».

## Требования

- Python 3.12
- uv
- Docker
- Docker Compose

## Запуск

Создать файл настроек:

    cp .env.example .env

Указать собственный пароль PostgreSQL
в POSTGRES_PASSWORD и DATABASE_URL.

Собрать и запустить приложение:

    docker compose up -d --build

Приложение: http://localhost:8000

Swagger UI: http://localhost:8000/docs

## Конфигурация

| Переменная | Назначение |
|---|---|
| GREETING | Приветствие |
| POSTGRES_PASSWORD | Пароль PostgreSQL |
| DATABASE_URL | Строка подключения к базе |

Настройки собраны в config.py через pydantic-settings.
Пример настроек находится в .env.example.
Настоящие секреты хранятся в .env и не попадают в Git.

## Эндпоинты

| Метод | Путь | Назначение |
|---|---|---|
| GET | / | Приветствие |
| GET | /health | Проверка состояния приложения |
| GET | /messages | Получение сообщений |
| POST | /messages | Добавление сообщения |

Пример добавления сообщения:

    curl -X POST http://localhost:8000/messages \
      -H "Content-Type: application/json" \
      -d '{"author":"Student","text":"Hello","topic":"Test"}'

Поле topic является необязательным.

## Тестирование

    uv sync --locked
    uv run ruff check .
    uv run pytest -v

## CI/CD

GitHub Actions выполняет проверки Ruff и pytest
на каждый push и pull request.

После успешных проверок ветки main образ
публикуется в GHCR с тегом latest.

При отправке Git-тега vX.Y.Z создаётся образ
с соответствующим номером версии.

Реестр образов:

    ghcr.io/miifff-fs/guestbook-workshop

## Развёртывание

Для запуска опубликованной версии используется
compose.prod.yaml.

    APP_VERSION=v1.1.0 docker compose -f compose.prod.yaml pull app
    APP_VERSION=v1.1.0 docker compose -f compose.prod.yaml up -d

Проверка:

    docker compose -f compose.prod.yaml ps
    curl -fsS http://localhost:8000/health

## Откат

Для возврата к предыдущей версии необходимо
изменить тег образа:

    APP_VERSION=v1.0.0 docker compose -f compose.prod.yaml pull app
    APP_VERSION=v1.0.0 docker compose -f compose.prod.yaml up -d

Данные PostgreSQL сохраняются в volume pgdata.

Миграция версии 1.1.0 добавляет необязательную
колонку topic. Старая версия приложения
продолжает работать с изменённой схемой базы.

Используется простая стратегия замены контейнера.
При обновлении возможен кратковременный простой.

## Остановка

    docker compose down

Для эксплуатационного окружения:

    docker compose -f compose.prod.yaml down

Не использовать флаг -v, если необходимо сохранить данные.

## Документация

- CHANGELOG.md — история релизов.
- RUNBOOK.md — инструкция при сбоях.