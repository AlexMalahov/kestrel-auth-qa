from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


OUT = Path("reports/TASK-5439_bug_post_code_empty_user_data.docx")
OUT.parent.mkdir(parents=True, exist_ok=True)


def h1(doc, text):
    p = doc.add_heading(text, level=1)
    return p


def h2(doc, text):
    return doc.add_heading(text, level=2)


def h3(doc, text):
    return doc.add_heading(text, level=3)


def para(doc, text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    return p


def bullet(doc, text):
    return doc.add_paragraph(text, style="List Bullet")


def numbered(doc, text):
    return doc.add_paragraph(text, style="List Number")


def code(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    return p


def table(doc, rows, headers):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Light Grid Accent 1"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = str(val)
    return t


doc = Document()

title = doc.add_heading("Баг-репорт", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.LEFT

para(
    doc,
    "POST /v1/auth-kestrel/post-code возвращает 500 Internal Server Error "
    "при пустом user_data",
    bold=True,
)

# --- Метаданные ---
h1(doc, "Метаданные")
table(
    doc,
    [
        ["Проект", "Kestrel платформа"],
        ["Компонент", "Auth Service (authorization_service)"],
        ["Родительская задача", "TASK-5439 [BE] Kestrel ошибка в сервисе авторизации"],
        ["Родительский тикет", "TASK-5295 [STORY] Общие доработки и исправление ошибок по турверсу (спринт 26.13)"],
        ["Тип", "Ошибка"],
        ["Приоритет", "Высокий"],
        ["Severity", "Medium — падение сервиса на невалидном вводе от клиента"],
        ["Окружение", "Дев-стенд"],
        ["URL", "https://auth.example.test/v1/auth-kestrel/post-code"],
        ["Обнаружено", "Прогон негативных тестов QA, проект kestrel-auth-qa"],
        ["Автор", "Александр Малахов (QA)"],
        ["Исполнитель", "Никита Сысоев"],
    ],
    ["Поле", "Значение"],
)

# --- Описание ---
h1(doc, "Описание")
para(
    doc,
    "При отправке запроса на получение кода авторизации с пустым значением "
    "user_data сервис возвращает 500 Internal Server Error вместо ожидаемого "
    "422 Unprocessable Entity. Ввод от клиента не проходит предварительную "
    "валидацию и доходит до внутренней логики сервиса, где пустая строка "
    "не обрабатывается и приводит к необработанному исключению.",
)

# --- Шаги воспроизведения ---
h1(doc, "Шаги воспроизведения")
numbered(doc, "Подготовить запрос:")
bullet(doc, "метод: POST")
bullet(doc, "URL: https://auth.example.test/v1/auth-kestrel/post-code")
bullet(doc, "заголовки: Content-Type: application/json, api_key: <API_KEY дев-стенда>")
bullet(doc, 'тело: {"user_data": "", "app_type": "kestrel"}')
numbered(doc, "Выполнить запрос.")
code(
    doc,
    "curl -i -X POST 'https://auth.example.test/v1/auth-kestrel/post-code' \\\n"
    "  -H 'Content-Type: application/json' \\\n"
    "  -H 'api_key: <API_KEY>' \\\n"
    "  -d '{\"user_data\":\"\",\"app_type\":\"kestrel\"}'",
)
numbered(doc, "Проверить код ответа и тело.")

# --- Фактический результат ---
h1(doc, "Фактический результат")
bullet(doc, "HTTP-статус: 500 Internal Server Error")
bullet(doc, "Тело ответа: Internal Server Error")
bullet(doc, "Воспроизводимость: 100% (стабильно)")
para(doc, "Пример вывода автотеста:", italic=True)
code(
    doc,
    "tests\\negative\\test_invalid_email.py F....\n"
    "FAILED tests\\negative\\test_invalid_email.py::test_post_code_with_invalid_user_data[]\n\n"
    "AssertionError: Internal Server Error\n"
    "assert 500 in (200, 422)\n"
    " +  where 500 = <Response [500 Internal Server Error]>.status_code",
)

# --- Ожидаемый результат ---
h1(doc, "Ожидаемый результат")
bullet(doc, "HTTP-статус: 422 Unprocessable Entity")
bullet(doc, "Тело ответа: стандартный HTTPValidationError Pydantic, например:")
code(
    doc,
    '{\n'
    '  "detail": [\n'
    '    {\n'
    '      "loc": ["body", "user_data"],\n'
    '      "msg": "user_data must not be empty",\n'
    '      "type": "value_error"\n'
    '    }\n'
    '  ]\n'
    '}',
)
para(
    doc,
    "Либо осмысленный 400 Bad Request с сообщением: "
    "«user_data не может быть пустым».",
)

# --- Дополнительные наблюдения ---
h1(doc, "Дополнительные наблюдения")
para(
    doc,
    "Проверены ещё 4 невалидных значения user_data. Все вернули 200 или 422, "
    "500 воспроизводится только на пустой строке:",
)
table(
    doc,
    [
        ['""', "500", "баг"],
        ['"not-an-email"', "200 или 422", "ок"],
        ['"user@"', "200 или 422", "ок"],
        ['"@example.com"', "200 или 422", "ок"],
        ['"a b c@example.com"', "200 или 422", "ок"],
    ],
    ["Значение user_data", "Фактический статус", "Комментарий"],
)
para(doc, "Рекомендую дополнительно проверить кейсы:", bold=True)
bullet(doc, "user_data = null")
bullet(doc, 'user_data = "   " (только пробелы)')
bullet(doc, "user_data строкой длиной 10 000+ символов")
bullet(doc, "user_data с emoji / не-ASCII символами")

# --- Влияние ---
h1(doc, "Влияние")
numbered(doc, "Мониторинг. 500 обычно считается аварией. Посторонний трафик с пустым user_data будет постоянно поднимать алерты и маскировать реальные отказы сервиса.")
numbered(doc, "Логи. В логи уходят внутренние трейсбеки, что засоряет диагностику.")
numbered(doc, "Клиенты. Фронт, если отправит пустое поле, вместо понятной ошибки валидации получит «сервис недоступен» и покажет пользователю неверный текст.")

# --- Предполагаемая причина ---
h1(doc, "Предполагаемая причина (для разработчика, не проверено)")
para(
    doc,
    "RequestRegistrationSchema.user_data в OpenAPI объявлено как type: string "
    "без min_length и без format. Пустая строка проходит Pydantic-валидацию "
    "и доходит до логики определения типа user_data (email или телефон). "
    "Внутри, вероятно, вызывается проверка формата или библиотека email_validator, "
    "которая на пустой строке кидает исключение, не обёрнутое в HTTPException.",
)

# --- Предлагаемые варианты исправления ---
h1(doc, "Предлагаемые варианты исправления")
bullet(doc, "В схеме RequestRegistrationSchema добавить ограничение: user_data: str = Field(..., min_length=1).")
bullet(doc, "В сервисе перед отправкой явно валидировать user_data: непустая строка, приводится к strip(), затем проверка «email или телефон».")
bullet(doc, "Оборачивать потенциальные исключения в HTTPException(status_code=422, ...) с постоянным текстом, без утечки внутренних деталей.")

# --- Артефакты ---
h1(doc, "Артефакты")
bullet(doc, "Файл теста: tests/negative/test_invalid_email.py")
bullet(doc, "Отчёт прогона: reports/run1.html (pytest-html)")
bullet(doc, "Команда воспроизведения: pytest tests/negative/test_invalid_email.py::test_post_code_with_invalid_user_data -v")
bullet(doc, "Приложить полный HTTP-обмен (запрос/ответ) с дев-стенда без API_KEY в тексте.")

# --- Безопасность ---
h1(doc, "Примечание по безопасности")
para(
    doc,
    "API_KEY и QA_PASSWORD, использованные при отладке, были засвечены "
    "в промежуточной переписке. Рекомендую сменить пароль QAMalahov@yandex.ru "
    "и ротировать текущий api_key дев-стенда. В сам баг-репорт ключ не включён.",
)

doc.save(OUT)
print(f"saved: {OUT}")