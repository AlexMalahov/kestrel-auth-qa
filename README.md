# Kestrel Auth QA

Проект тестирования задачи TASK-5439 — [BE] Kestrel ошибка в сервисе авторизации.

## Установка

python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env

## Запуск

pytest
pytest -m functional -v
pytest -m negative -v

## Безопасность

API_KEY и QA_PASSWORD — только в .env, файл в .gitignore.
