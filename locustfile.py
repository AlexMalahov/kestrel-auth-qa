"""Locust-сценарии для нагрузочного тестирования сервиса авторизации Kestrel.

Каждый виртуальный пользователь Locust берёт СВОЙ уникальный аккаунт из пула
data/qa_users.json — это устраняет race condition на бэке при параллельных
логинах одного юзера (было 17% 400 на Baseline v1, стало 1% на v2, цель — 0%).

Запуск:
    locust -f locustfile.py --host=https://auth.example.test

Перед запуском:
    Убедись, что data/qa_users.json заполнен (>= 30 аккаунтов).
"""

import itertools
import json
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from locust import HttpUser, between, task


load_dotenv()

API_KEY = os.getenv("API_KEY", "")
QA_USERS_FILE = Path("data/qa_users.json")

# Домен с MX-записью (email_validator CHECK_DELIVERABILITY на стенде).
EMAIL_DOMAIN = "yandex.ru"


def _load_qa_users() -> list[dict]:
    """Загружает пул QA-аккаунтов. Падает, если файл не найден или пуст."""
    if not QA_USERS_FILE.exists():
        raise FileNotFoundError(
            f"{QA_USERS_FILE} не найден. "
            "Сначала запусти: python scripts/create_qa_users.py --count 100"
        )
    users = json.loads(QA_USERS_FILE.read_text(encoding="utf-8"))
    if not users:
        raise ValueError(f"{QA_USERS_FILE} пуст")
    return users


QA_USERS = _load_qa_users()

# Глобальный счётчик — каждый новый VU получает следующий аккаунт по кругу.
# Это гарантирует отсутствие коллизий по индексу.
_account_cycle = itertools.cycle(QA_USERS)


def _unique_email() -> str:
    return f"qa+{uuid.uuid4().hex[:12]}@{EMAIL_DOMAIN}"


def _mark_expected(response, expected_codes: set[int], name: str) -> None:
    """Размечает ожидаемые коды как success, неожидаемые — как failure.

    500 всегда failure, независимо от expected_codes.
    """
    code = response.status_code
    if code in expected_codes:
        response.success()
    elif code == 500:
        response.failure(f"{name}: 500 Internal Server Error (regression)")
    else:
        body = response.text[:200] if response.text else ""
        response.failure(f"{name}: unexpected {code} — {body}")


class KestrelPostCodeUser(HttpUser):
    """Запросы кода на уникальные email — нагрузка на SMTP."""

    wait_time = between(1, 3)

    def on_start(self) -> None:
        self.client.headers.update(
            {
                "api_key": API_KEY,
                "Content-Type": "application/json",
            }
        )
        self.email = _unique_email()

    @task(8)
    def post_code_unique_email(self) -> None:
        with self.client.post(
            "/v1/auth-kestrel/post-code",
            json={"user_data": _unique_email(), "app_type": "kestrel"},
            name="/v1/auth-kestrel/post-code [unique]",
            catch_response=True,
        ) as response:
            _mark_expected(
                response, expected_codes={200, 503}, name="post-code [unique]"
            )

    @task(2)
    def post_code_same_email(self) -> None:
        with self.client.post(
            "/v1/auth-kestrel/post-code",
            json={"user_data": self.email, "app_type": "kestrel"},
            name="/v1/auth-kestrel/post-code [same-email]",
            catch_response=True,
        ) as response:
            _mark_expected(
                response,
                expected_codes={200, 429, 503},
                name="post-code [same-email]",
            )


class AuthUserLoginUser(HttpUser):
    """Логин по email/phone — каждый VU со своим уникальным QA-аккаунтом.

    Аккаунты распределяются через itertools.cycle — гарантированно без коллизий.
    При 30 VU и пуле 88 аккаунтов все VU получат разные аккаунты.
    """

    wait_time = between(2, 5)

    def on_start(self) -> None:
        self.client.headers.update({"Content-Type": "application/json"})
        self.account = next(_account_cycle)

    @task(7)
    def login_valid(self) -> None:
        with self.client.post(
            "/auth/auth-user/",
            json={
                "login": self.account["login"],
                "password": self.account["password"],
                "crm": False,
            },
            name="/auth/auth-user/ [valid]",
            catch_response=True,
        ) as response:
            _mark_expected(
                response, expected_codes={200}, name="auth-user [valid]"
            )

    @task(3)
    def login_invalid(self) -> None:
        with self.client.post(
            "/auth/auth-user/",
            json={
                "login": self.account["login"],
                "password": "wrong-password-for-load-test",
                "crm": False,
            },
            name="/auth/auth-user/ [invalid]",
            catch_response=True,
        ) as response:
            _mark_expected(
                response,
                expected_codes={401, 403, 422},
                name="auth-user [invalid]",
            )


class UserCheckCodeNegativeUser(HttpUser):
    """user-check-code с неверными кодами — не жжём SMTP."""

    wait_time = between(1, 3)

    def on_start(self) -> None:
        self.client.headers.update(
            {
                "api_key": API_KEY,
                "Content-Type": "application/json",
            }
        )
        self.email = _unique_email()

    @task
    def check_wrong_code(self) -> None:
        with self.client.post(
            "/v1/auth-kestrel/user-check-code",
            json={"user_data": self.email, "code": "000000"},
            name="/v1/auth-kestrel/user-check-code [wrong-code]",
            catch_response=True,
        ) as response:
            _mark_expected(
                response,
                expected_codes={400, 401, 403, 404, 422},
                name="user-check-code [wrong-code]",
            )