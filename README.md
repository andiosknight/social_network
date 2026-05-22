cat << 'EOF' > README.md

\# Домашнее задание: Базовый скелет социальной сети (Монолит на FastAPI + PostgreSQL)



\## Цель работы

Разработка базового скелета социальной сети (монолитного приложения) с возможностью регистрации, авторизации и просмотра анкет пользователей.



\## Ход выполнения работы

1\. Создан скрипт инициализации `init.sql`.

2\. Развернута база данных PostgreSQL в контейнере Docker.

3\. Разработано монолитное приложение на FastAPI в файле `main.py`. Все SQL-запросы параметризованы для защиты от инъекций.

4\. Сервер приложений упакован в Docker-контейнер для обхода проблем с переменными окружения Windows.

5\. Работа верифицирована через встроенный интерактивный интерфейс Swagger UI по адресу http://localhost:8000/docs.



\## Инструкция по локальному запуску

1\. Запустить БД: `docker run --name social-db -p 5432:5432 -e POSTGRES\_PASSWORD=secret -d postgres`

2\. Создать таблицы: `docker exec -i social-db psql -U postgres -d postgres < init.sql`

3\. Запустить приложение: `docker run -d --name social-app -p 8000:8000 -v "${PWD}:/app" -w /app python:3.10-slim sh -c "pip install fastapi uvicorn psycopg2-binary bcrypt \&\& uvicorn main:app --host 0.0.0.0 --port 8000"`

EOF



