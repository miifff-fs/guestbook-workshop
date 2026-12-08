# Runbook

Инструкция по эксплуатации гостевой книги.

## 1. Сервис не отвечает

Симптом: приложение недоступно или возвращает ошибки.

### Диагностика

    curl -fsS http://localhost:8000/health
    docker compose -f compose.prod.yaml ps
    docker compose -f compose.prod.yaml logs --tail=50 app

### Действия

Если контейнер остановлен, запустить стек
с нужной версией приложения.

Если контейнер работает, но не отвечает, перезапустить:

    docker compose -f compose.prod.yaml restart app

### Проверка

    curl -fsS http://localhost:8000/health
    curl -fsS http://localhost:8000/messages

Если проблема появилась после релиза,
выполнить откат согласно разделу 3.

Если проблема не устранена за 15 минут,
сообщить владельцу сервиса.

## 2. База данных недоступна

Симптом: запросы к /messages возвращают ошибку.

### Диагностика

    docker compose -f compose.prod.yaml ps
    docker compose -f compose.prod.yaml logs --tail=50 db
    docker compose -f compose.prod.yaml exec db pg_isready -U guestbook -d guestbook

### Действия

Запустить базу данных:

    docker compose -f compose.prod.yaml up -d db

Проверить настройки подключения в .env и compose.prod.yaml.

### Проверка

    docker compose -f compose.prod.yaml exec db pg_isready -U guestbook -d guestbook
    curl -fsS http://localhost:8000/messages

Если база не восстановилась, проверить её логи
и сообщить владельцу сервиса.

Не удалять volume pgdata.

## 3. Ошибка после релиза

Симптом: после обновления приложение работает некорректно.

### Диагностика

    docker compose -f compose.prod.yaml ps
    docker compose -f compose.prod.yaml logs --tail=50 app

### Откат

Вернуться к предыдущей стабильной версии v1.0.0:

    APP_VERSION=v1.0.0 docker compose -f compose.prod.yaml pull app
    APP_VERSION=v1.0.0 docker compose -f compose.prod.yaml up -d

### Проверка

    docker compose -f compose.prod.yaml ps
    curl -fsS http://localhost:8000/health
    curl -fsS http://localhost:8000/messages

Убедиться, что приложение запущено на версии v1.0.0
и ранее добавленные сообщения сохранились.

Схема базы не откатывается, поскольку добавление
необязательной колонки topic обратно совместимо.

Если откат не помог, сообщить владельцу сервиса.

## 4. Безопасность

- Не публиковать файл .env.
- Не передавать пароли и токены третьим лицам.
- Не удалять данные PostgreSQL при обновлении приложения.
- Не использовать docker compose down -v.
- При утечке действующего пароля заменить его.