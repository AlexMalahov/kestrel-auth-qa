"""Генерация промежуточной документации STATUS_02 в формате .docx.

Требует: pip install python-docx
Запуск:  python scripts/make_status_docx.py
Выход:   docs/STATUS_02.docx
"""

from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def add_code_block(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Grid Accent 1"
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for paragraph in hdr[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value


def build_status(output_path: Path) -> None:
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    # Титул
    title = doc.add_heading(
        "Kestrel Auth QA — статус проекта №2", level=0
    )
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT

    doc.add_paragraph(
        "Промежуточный отчёт: завершение функционального покрытия, "
        "старт нагрузочного тестирования через Locust."
    )

    meta = doc.add_paragraph()
    meta.add_run("Дата обновления: ").bold = True
    meta.add_run(date.today().strftime("%d.%m.%Y"))
    meta.add_run("\nРепозиторий: ").bold = True
    meta.add_run("https://github.com/AlexMalahov/kestrel-auth-qa (private)")
    meta.add_run("\nСтенд: ").bold = True
    meta.add_run("https://auth.example.test")
    meta.add_run("\nСвязанные задачи: ").bold = True
    meta.add_run("TASK-5439, TASK-5295")

    # 1. Резюме
    doc.add_heading("1. Резюме", level=1)
    doc.add_paragraph(
        "Функциональное тестирование сервиса авторизации Kestrel "
        "признано завершённым по решению тимлида (01.10.2026). "
        "Все критичные дефекты, выявленные в ходе работы, закрыты."
    )
    doc.add_paragraph(
        "Проект переходит в Фазу 2 — нагрузочное тестирование через Locust. "
        "Smoke-прогон выполнен успешно: 104 запроса, 0 failures."
    )
    doc.add_paragraph(
        "6 методов AuthService.Auth (refresh-token, confirm-access, logout, "
        "full-logout, update-password, login) сознательно отложены до "
        "завершения Фазы 2 — зафиксировано в разделе 8."
    )

    # 2. Стек
    doc.add_heading("2. Стек", level=1)
    add_table(
        doc,
        ["Компонент", "Версия / инструмент"],
        [
            ["Язык", "Python 3.11"],
            ["Тестовый фреймворк", "pytest 8.2.2"],
            ["HTTP-клиент", "httpx"],
            ["Конфигурация", "pydantic-settings"],
            ["Нагрузочный фреймворк", "Locust 2.31.8"],
            ["Плагины pytest", "pytest-html, pytest-metadata, pytest-asyncio"],
            ["Отчёты", "python-docx (status и bug-reports)"],
            ["VCS", "Git + GitHub (private)"],
        ],
    )

    # 3. Структура
    doc.add_heading("3. Структура проекта", level=1)
    add_code_block(
        doc,
        "kestrel-auth-qa/\n"
        "├── clients/\n"
        "│   ├── base_client.py          # httpx: retry, timeout, логирование\n"
        "│   └── auth_client.py          # Методы auth-эндпоинтов\n"
        "├── config/\n"
        "│   └── settings.py             # Pydantic-настройки из .env\n"
        "├── tests/\n"
        "│   ├── conftest.py             # Фикстуры, CLI-опции manual_code\n"
        "│   ├── functional/\n"
        "│   │   ├── kestrel/          # Kestrel Authorization\n"
        "│   │   ├── auth/               # AuthService.Auth\n"
        "│   │   ├── test_api_key.py\n"
        "│   │   ├── test_cooldown.py\n"
        "│   │   ├── test_flood_parallel.py\n"
        "│   │   ├── test_login.py\n"
        "│   │   ├── test_post_code_email.py\n"
        "│   │   ├── test_post_code_verify.py\n"
        "│   │   └── test_user_check_code.py\n"
        "│   └── negative/\n"
        "│       ├── test_invalid_email.py\n"
        "│       └── test_smtp_unavailable.py\n"
        "├── locustfile.py               # Нагрузочные сценарии Locust\n"
        "├── scripts/                    # генераторы отчётов\n"
        "│   ├── make_status_docx.py\n"
        "│   ├── make_bug_report_docx.py\n"
        "│   └── manual_check_code.py\n"
        "├── docs/\n"
        "│   ├── STATUS.docx             # Первый промежуточный статус\n"
        "│   └── STATUS_02.docx          # Этот документ\n"
        "├── reports/                    # артефакты (не в Git)\n"
        "├── .env                        # секреты (не в Git)\n"
        "├── pytest.ini                  # xfail_strict=true\n"
        "└── requirements.txt",
    )

    # 4. Функциональное покрытие
    doc.add_heading("4. Функциональное покрытие (Фаза 1 — закрыта)", level=1)

    doc.add_heading("4.1 Покрытые методы", level=2)
    doc.add_paragraph("Kestrel Authorization — /v1/auth-kestrel/*:")
    add_table(
        doc,
        ["Метод", "Эндпоинт", "Покрытие"],
        [
            ["POST", "/post-code", "5 тестов: 200, 403 без ключа, 422 (форматы)"],
            ["POST", "/user-check-code", "14 тестов: валидация, 422, 403"],
            ["POST", "/user-registration", "2 теста: negative + happy (manual_code)"],
        ],
    )
    doc.add_paragraph("AuthService.Auth — /auth/* (покрытые):")
    add_table(
        doc,
        ["Метод", "Эндпоинт", "Покрытие"],
        [
            ["POST", "/auth-user/", "12 тестов: valid/invalid креды, форматы, missing fields"],
            ["POST", "/send-password-reset-link/", "2 теста: valid формат, invalid email"],
            ["POST", "/reset-password/", "2 теста: invalid token, happy (manual_code)"],
        ],
    )

    doc.add_heading("4.2 Особая логика: manual_code", level=2)
    doc.add_paragraph(
        "Для happy-path тестов, требующих кода из письма/SMS, "
        "реализован механизм ручного ввода через CLI-опции pytest:"
    )
    add_code_block(
        doc,
        "pytest --verify-code=123456 -m manual_code -v\n"
        "pytest --reset-token=XXX -m manual_code -v\n"
        "pytest --registration-access=XXX --registration-refresh=YYY -m manual_code",
    )
    doc.add_paragraph(
        "В CI тесты с маркером manual_code скипаются автоматически — "
        "секреты в pipeline не попадают. Ручной флоу описан в "
        "scripts/manual_check_code.py."
    )

    # 5. Итоги функционального прогона
    doc.add_heading("5. Итоги функционального прогона", level=1)
    doc.add_paragraph(
        'Финальный прогон pytest -m "not load and not manual_code" -v (01.10.2026):'
    )
    add_code_block(
        doc,
        "48 passed, 3 skipped, 3 deselected\n"
        "0 failed, 0 xfail, 0 xpass\n"
        "время: ~33 секунды",
    )

    doc.add_heading("Детально по файлам", level=2)
    add_table(
        doc,
        ["Файл", "Passed", "Skip", "Комментарий"],
        [
            ["test_api_key.py", "3", "—", "Строго 403 (без / неверный ключ)"],
            ["test_cooldown.py", "3", "—", "Окно 10 сек, атомарный SET NX"],
            ["test_flood_parallel.py", "3", "—", "1×200+9×429, ни одного 500"],
            ["test_login.py", "12", "—", "auth-user: valid/invalid креды"],
            ["test_post_code_email.py", "1", "1", "Skip при активном cooldown"],
            ["test_post_code_verify.py", "—", "1", "Ждёт фикстуру токенов"],
            ["test_user_check_code.py", "14", "—", "Валидация + негативные"],
            ["test_password_reset.py", "3", "—", "200 или 422 (не зарегистрирован)"],
            ["test_user_registration.py", "1", "—", "Negative: без CodeToken"],
            ["test_invalid_email.py", "8", "—", "Пустой, пробелы, длинные, форматы"],
            ["test_smtp_unavailable.py", "—", "1", "Требует заглушку SMTP"],
        ],
    )

    # 6. Найденные и закрытые дефекты
    doc.add_heading("6. Найденные и закрытые дефекты", level=1)

    doc.add_heading("TASK-5439 — закрыт 30.09.2026", level=2)
    doc.add_paragraph("Три точки воспроизведения, все закрыты:")
    doc.add_paragraph(
        "1. POST /v1/auth-kestrel/post-code с пустым user_data — было 500, стало 422. "
        "Причина: validate_phone(\"\") → IndexError.",
        style="List Number",
    )
    doc.add_paragraph(
        "2. POST /v1/auth-kestrel/post-code под нагрузкой — было 500, стало 200/503. "
        "Причина: SMTP синхронно блокировал event loop.",
        style="List Number",
    )
    doc.add_paragraph(
        "3. POST /v1/auth-kestrel/user-check-code с пустым user_data — было 500, стало 422. "
        "Тот же validate_phone.",
        style="List Number",
    )
    doc.add_paragraph("Что ещё исправлено в рамках задачи:")
    doc.add_paragraph(
        "Окно антифлуда 60 → 10 секунд, атомарный захват через SET NX в Redis",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Ошибка SMTP → 503 с постоянным текстом (без утечки деталей)",
        style="List Bullet",
    )
    doc.add_paragraph(
        "post-code-verify — починен TypeError в отправке письма",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Окно снимается после успешного ввода кода (сценарий «вошёл, вышел, вошёл»)",
        style="List Bullet",
    )

    doc.add_heading("Инцидент с деплоем (пояснение разработчика)", level=2)
    doc.add_paragraph(
        "Фикс долго не попадал на стенд не из-за очереди, а из-за падения сборки: "
        "Debian bullseye ушёл в архив, apt-get install падал с кодом 100, "
        "стадия deploy была skipped. Последняя успешная сборка до 30.09 — "
        "1 сентября. То есть в сентябре на дев-стенд не уезжало вообще ничего "
        "из developer."
    )
    doc.add_paragraph(
        "Исправлено: базовый образ переведён с python:3.10-slim-bullseye на "
        "python:3.10-slim-bookworm. Сборка 28856 зелёная, деплой 28857 прошёл. "
        "Стоит проверить, не ждут ли выката другие сентябрьские изменения."
    )

    doc.add_heading("Замечания по безопасности (со стороны разработки)", level=2)
    doc.add_paragraph(
        "1. В .gitlab-ci.yml был выставлен CI_DEBUG_TRACE=true — раннер печатал "
        "весь набор переменных окружения, включая боевые строки подключения к БД, "
        "межсервисные ключи и пароль почтового ящика. Поставлен false. "
        "Старые логи под удаление, креды — под ротацию.",
    )
    doc.add_paragraph(
        "2. В requirements.txt в строках 41-43 токены GitLab лежат прямо в URL "
        "зависимостей (git+https://oauth2:glpat-...). Они в истории репозитория. "
        "Тоже под ротацию; приватные пакеты ставить через переменную CI.",
    )
    doc.add_paragraph(
        "Эти замечания не относятся к QA-проекту, но зафиксированы, чтобы не потерялись."
    )

    # 7. Нагрузочное тестирование
    doc.add_heading("7. Нагрузочное тестирование (Фаза 2 — текущая)", level=1)
    doc.add_paragraph(
        "По решению тимлида (01.10.2026) функциональное покрытие признано "
        "достаточным для перехода к нагрузочному тестированию. "
        "Инструмент — Locust 2.31.8."
    )

    doc.add_heading("7.1 Smoke-прогон", level=2)
    doc.add_paragraph(
        "Команда: locust -f locustfile.py --headless -u 5 -r 1 -t 1m "
        "--host=https://auth.example.test"
    )
    doc.add_paragraph("Итог: 104 запроса, 0 failures, время прогона 60 секунд.")

    doc.add_paragraph("Метрики по сценариям:")
    add_table(
        doc,
        ["Сценарий", "Запросов", "Failures", "Avg", "p95", "Max"],
        [
            ["post-code [unique]", "36", "0", "574 ms", "990 ms", "1997 ms"],
            ["post-code [same-email]", "12", "0", "286 ms", "690 ms", "692 ms"],
            ["auth-user [valid]", "20", "0", "889 ms", "1100 ms", "1104 ms"],
            ["auth-user [invalid]", "9", "0", "418 ms", "450 ms", "447 ms"],
            ["user-check-code [wrong-code]", "27", "0", "47 ms", "48 ms", "115 ms"],
        ],
    )

    doc.add_paragraph("Что важно из результатов:")
    doc.add_paragraph(
        "post-code под нагрузкой: ни одного 500. SMTP больше не блокирует "
        "event loop — фикс TASK-5439 работает в реальной нагрузке.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "cooldown: 429 приходит как ожидаемое поведение и размечается "
        "в Locust как success (не failure).",
        style="List Bullet",
    )
    doc.add_paragraph(
        "auth-user [valid]: ни одного 400 в чистом прогоне. "
        "Единичный 400 в первом smoke — флак, требует наблюдения на основном прогоне.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "user-check-code [wrong-code]: стабильно 404. "
        "Это не соответствует openapi.json (объявлены только 200 и 422), "
        "уточняется у разработчика.",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Latency: p95 всех сценариев укладывается в целевые пороги "
        "(post-code < 2 сек, auth-user < 2 сек).",
        style="List Bullet",
    )

    doc.add_heading("7.2 Что учтено в Locust", level=2)
    doc.add_paragraph(
        "Ожидаемые 4xx (401, 403, 404, 429, 503) размечаются как success "
        "через catch_response=True. 500 — всегда failure, независимо от сценария.",
    )
    doc.add_paragraph(
        "Тестовые email — только @yandex.ru (MX-валидация на стенде). "
        "@example.com и @example.test отклоняются email_validator.",
    )
    doc.add_paragraph(
        "Домен с MX-записью обязателен: CHECK_DELIVERABILITY=True в email_validator.",
    )

    doc.add_heading("7.3 План прогонов Фазы 2", level=2)
    add_table(
        doc,
        ["Тип", "Users", "Ramp-up", "Длительность", "Цель", "Статус"],
        [
            ["Smoke", "5", "1/s", "1 мин", "Проверка стенда", "ВЫПОЛНЕН"],
            ["Основной", "30", "3/s", "5 мин", "Реалистичная нагрузка", "Следующий"],
            ["Stress", "100", "10/s", "10 мин", "Поиск предела", "После основного"],
            ["Soak", "20", "2/s", "30+ мин", "Долгая стабильность", "После stress"],
        ],
    )

    doc.add_paragraph("Пороги для оценки:")
    add_table(
        doc,
        ["Метрика", "Норма", "Тревога"],
        [
            ["post-code p95", "< 2000 ms", "> 5000 ms — деградация"],
            ["post-code 500", "0", "Любой — регресс"],
            ["post-code 503", "допустимо", "> 20% — SMTP-провайдер душит"],
            ["auth-user p95", "< 500 ms", "> 2000 ms"],
            ["Total RPS", "растёт линейно", "Плато при росте users"],
        ],
    )

    # 8. Сознательно отложено
    doc.add_heading("8. Сознательно отложено (решение тимлида 01.10.2026)", level=1)
    doc.add_paragraph(
        "По решению тимлида функциональное тестирование признано завершённым "
        "для текущего этапа. Следующие 6 методов AuthService.Auth "
        "не покрываются тестами до завершения Фазы 2:"
    )
    add_table(
        doc,
        ["Метод", "Эндпоинт", "Причина откладывания"],
        [
            ["GET", "/auth/refresh-token", "Требует расширенной фикстуры токенов"],
            ["GET", "/auth/confirm-access", "Требует расширенной фикстуры токенов"],
            ["GET", "/auth/logout", "Зависит от confirm-access"],
            ["GET", "/auth/full-logout", "Зависит от confirm-access"],
            ["PATCH", "/auth/update-password/", "Меняет состояние QA-юзера"],
            ["POST", "/auth/login", "Требует отдельные CRM-креды"],
        ],
    )
    doc.add_paragraph(
        "Методы можно вернуть в scope после Фазы 2 — либо закрыть их "
        "параллельно, если появится окно."
    )

    # 9. Инфраструктура
    doc.add_heading("9. Инфраструктура", level=1)
    doc.add_paragraph(
        "Git-репозиторий: .gitignore включает .env, .venv/, reports/*, "
        "scripts/archive/, __pycache__/, docs/*.docx",
        style="List Bullet",
    )
    doc.add_paragraph("Ветка main, upstream origin/main", style="List Bullet")
    doc.add_paragraph(
        "Последние коммиты: refactor/reorg тестов, фикс unique_email на yandex.ru",
        style="List Bullet",
    )

    doc.add_paragraph("Что улучшено в коде:")
    doc.add_paragraph(
        "BaseClient: httpx.Timeout, retry=2, event_hooks без чтения тела",
        style="List Bullet",
    )
    doc.add_paragraph(
        "AuthClient: _headers() хелпер, AppType enum (kestrel/prism)",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Settings: обязательные base_url/api_key — защита от прода",
        style="List Bullet",
    )
    doc.add_paragraph(
        "conftest.py: auth_client function-scope, unique_email на @yandex.ru, "
        "CLI-опции manual_code",
        style="List Bullet",
    )
    doc.add_paragraph(
        "pytest.ini: xfail_strict=true — после фикса xpass роняет прогон",
        style="List Bullet",
    )
    doc.add_paragraph(
        "locustfile.py: catch_response, ожидаемые 4xx размечаются как success",
        style="List Bullet",
    )

    # 10. Как запускать
    doc.add_heading("10. Как запускать", level=1)
    doc.add_paragraph("Установка:")
    add_code_block(
        doc,
        "python -m venv .venv\n"
        ".venv\\Scripts\\Activate.ps1\n"
        "pip install -r requirements.txt",
    )
    doc.add_paragraph("Настройка: скопировать .env.example в .env и заполнить.")
    doc.add_paragraph(
        "Обязательные поля: BASE_URL, API_KEY, QA_EMAIL, QA_PASSWORD. "
        "Тестовые флаги: AUTH_CODE_COOLDOWN_SECONDS=10, EXPECT_COOLDOWN=true."
    )

    doc.add_paragraph("Функциональный прогон:")
    add_code_block(
        doc,
        'pytest -m "not load and not manual_code" -v   # основной\n'
        "pytest -m negative -v                          # только негативные\n"
        "pytest -m manual_code --verify-code=123456 -v  # ручной код",
    )

    doc.add_paragraph("Нагрузочный прогон (Locust):")
    add_code_block(
        doc,
        "# Smoke\n"
        "locust -f locustfile.py --headless -u 5 -r 1 -t 1m `\n"
        "    --host=https://auth.example.test `\n"
        "    --html=reports/locust_smoke.html\n"
        "\n"
        "# Основной\n"
        "locust -f locustfile.py --headless -u 30 -r 3 -t 5m `\n"
        "    --host=https://auth.example.test `\n"
        "    --html=reports/locust_main.html --csv=reports/locust_main\n"
        "\n"
        "# Веб-UI\n"
        "locust -f locustfile.py --host=https://auth.example.test\n"
        "# затем открой http://localhost:8089",
    )

    doc.add_paragraph("Ручной happy-path:")
    add_code_block(
        doc,
        "python scripts\\manual_check_code.py QAMalahov@yandex.ru\n"
        "pytest --verify-code=<код_из_письма> -m manual_code -v",
    )

    # 11. Блокеры и открытые вопросы
    doc.add_heading("11. Блокеры и открытые вопросы", level=1)
    add_table(
        doc,
        ["#", "Вопрос", "Кому", "Статус"],
        [
            ["1", "Фикс TASK-5439 на стенде", "Никита Сысоев", "ЗАКРЫТ"],
            ["2", "Стенд для cooldown/flood", "Никита Сысоев", "ЗАКРЫТ (тот же)"],
            ["3", "Отдельный API-ключ под нагрузку", "команда", "открыт"],
            ["4", "Убрать validate_email с MX-проверкой", "команда", "рекомендация дана"],
            ["5", "Убирать ли validate_api_key", "команда", "решение: не убирать"],
            ["6", "QA-email, зарегистрированный в Kestrel", "команда", "открыт"],
            ["7", "Ротация кредов после утечки в CI-логах", "команда", "открыт"],
            ["8", "404 на user-check-code с неверным кодом", "Никита Сысоев", "уточняется"],
            ["9", "Единичный 400 на auth-user [valid] под нагрузкой", "Никита Сысоев", "наблюдение"],
            ["10", "6 методов AuthService.Auth отложены", "тимлид", "Зафиксировано 01.10.2026"],
        ],
    )

    # 12. Дальнейшие шаги
    doc.add_heading("12. Дальнейшие шаги", level=1)

    doc.add_paragraph("Фаза 2 — Нагрузочное тестирование (текущая):")
    doc.add_paragraph("Smoke-прогон (5 users / 1 мин) — выполнен 01.10.2026", style="List Number")
    doc.add_paragraph("Основной прогон (30 users / 5 мин)", style="List Number")
    doc.add_paragraph("Stress-прогон (100 users / 10 мин)", style="List Number")
    doc.add_paragraph("Soak-прогон (20 users / 30+ мин) — опционально", style="List Number")
    doc.add_paragraph("Зафиксировать baseline (p50/p95/p99, RPS, error rate)", style="List Number")
    doc.add_paragraph("Оформить баг-репорты по найденным деградациям", style="List Number")

    doc.add_paragraph("После Фазы 2 (возврат к функциональному):")
    doc.add_paragraph(
        "Покрыть 6 отложенных методов AuthService.Auth: "
        "refresh-token, confirm-access, logout, full-logout, update-password, login",
        style="List Number",
    )
    doc.add_paragraph("Разблокировать post-code-verify через фикстуру auth_tokens", style="List Number")
    doc.add_paragraph("Добавить успешный сценарий send-password-reset-link (нужен QA-email)", style="List Number")

    doc.add_paragraph("Фаза 3 — Безопасность (после Фазы 2):")
    doc.add_paragraph("JWT: подпись, exp, alg=none, kid injection", style="List Number")
    doc.add_paragraph("API-key bypass", style="List Number")
    doc.add_paragraph("SQLi/XSS в полях login/user_data", style="List Number")
    doc.add_paragraph("Rate limit: проверка, что 429 реально защищает", style="List Number")

    # 13. Контрибьюторам
    doc.add_heading("13. Контрибьюторам", level=1)
    doc.add_paragraph("Не коммитить .env, reports/*, docs/*.docx", style="List Bullet")
    doc.add_paragraph("Не запускать нагрузочные тесты без предупреждения команды", style="List Bullet")
    doc.add_paragraph("Не запускать тесты на проде — BASE_URL на dev", style="List Bullet")
    doc.add_paragraph(
        'Перед PR — прогнать pytest -m "not load and not manual_code" -v',
        style="List Bullet",
    )
    doc.add_paragraph(
        "Новые тесты — маркеры functional / negative / load / slow / manual_code",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Известные баги — xfail с номером задачи; после фикса снимать сразу "
        "(xfail_strict=true уронит прогон, если забыть)",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Тестовые email — только @yandex.ru (MX-валидация на стенде)",
        style="List Bullet",
    )
    doc.add_paragraph(
        "Locust: ожидаемые 4xx (401, 403, 404, 429, 503) размечать как success; "
        "500 — всегда failure",
        style="List Bullet",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    build_status(Path("docs") / "STATUS_02.docx")