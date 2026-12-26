import os
import random
import uuid

import pytest

from clients.auth_client import AuthClient
from config.settings import settings


# ============================================================
# CLI-опции для ручного ввода кодов/токенов
# ============================================================

def pytest_addoption(parser):
    """Регистрирует CLI-опции для manual_code-тестов."""
    parser.addoption(
        "--verify-code",
        action="store",
        default=None,
        help="Код из письма/SMS для happy-path тестов user-check-code",
    )
    parser.addoption(
        "--reset-token",
        action="store",
        default=None,
        help="Токен из письма для теста reset-password",
    )
    parser.addoption(
        "--registration-access",
        action="store",
        default=None,
        help="Access-токен для теста user-registration",
    )
    parser.addoption(
        "--registration-refresh",
        action="store",
        default=None,
        help="Refresh-токен для теста user-registration",
    )


# ============================================================
# Основные фикстуры
# ============================================================

@pytest.fixture
def auth_client():
    with AuthClient() as client:
        yield client


@pytest.fixture(scope="session")
def base_url() -> str:
    return settings.base_url


@pytest.fixture(scope="session")
def qa_email() -> str:
    return settings.qa_email


@pytest.fixture(scope="session")
def qa_password() -> str:
    return settings.qa_password


@pytest.fixture(scope="session")
def cooldown() -> int:
    return settings.auth_code_cooldown_seconds


@pytest.fixture(scope="session")
def expect_cooldown() -> bool:
    if settings.expect_cooldown:
        return True
    return os.getenv("EXPECT_COOLDOWN", "false").lower() in {"1", "true", "yes"}


# ВАЖНО: домен должен иметь MX-запись.
# На стенде включён email_validator с CHECK_DELIVERABILITY=True.
# @example.com и @example.test отклоняются (нет MX на корне),
# адрес уходит в ветку телефона → 422 "номер телефона должен содержать только цифры".
# yandex.ru — доказанно рабочий домен (qa_email на нём проходит post-code).
TEST_EMAIL_DOMAIN = "yandex.ru"


@pytest.fixture
def unique_email() -> str:
    return f"qa+{uuid.uuid4().hex[:12]}@{TEST_EMAIL_DOMAIN}"


@pytest.fixture
def unique_phone() -> str:
    return f"+7999{random.randint(10_000_000, 99_999_999)}"


@pytest.fixture
def invalid_api_key() -> str:
    return "invalid-key-for-negative-tests"


# ============================================================
# Фикстуры для manual_code-тестов
# ============================================================

@pytest.fixture(scope="session")
def verify_code(request) -> str:
    """Код из письма/SMS. Передаётся через --verify-code или VERIFY_CODE."""
    value = request.config.getoption("--verify-code") or os.getenv("VERIFY_CODE")
    if not value:
        pytest.skip(
            "Код не передан. Запустите: pytest --verify-code=XXXXXX -m manual_code"
        )
    return value


@pytest.fixture(scope="session")
def reset_token(request) -> str:
    """Токен сброса пароля из письма."""
    value = request.config.getoption("--reset-token") or os.getenv("RESET_TOKEN")
    if not value:
        pytest.skip(
            "Токен сброса не передан. Запустите: pytest --reset-token=XXX -m manual_code"
        )
    return value


@pytest.fixture(scope="session")
def registration_tokens(request) -> tuple[str, str]:
    """Пара access/refresh для user-registration."""
    access = (
        request.config.getoption("--registration-access")
        or os.getenv("REGISTRATION_ACCESS")
    )
    refresh = (
        request.config.getoption("--registration-refresh")
        or os.getenv("REGISTRATION_REFRESH")
    )
    if not access or not refresh:
        pytest.skip(
            "Токены регистрации не переданы. Используйте "
            "--registration-access=... --registration-refresh=..."
        )
    return access, refresh