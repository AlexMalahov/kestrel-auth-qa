from pathlib import Path

ROOT = Path(__file__).parent


def write(rel_path: str, content: str) -> None:
    path = ROOT / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"written: {rel_path}")


# --- .env.example: добавить флаг ---
write(".env.example", '''\
BASE_URL=https://auth.example.test
DEV_BASE_URL=https://kestrel-dev.example.test

API_KEY=change_me
QA_EMAIL=change_me
QA_PASSWORD=change_me

AUTH_CODE_COOLDOWN_SECONDS=60
DEFAULT_TIMEOUT=15

# true — если фикс cooldown уже выкачен на стенд
EXPECT_COOLDOWN=false
''')

# --- config/settings.py: добавить expect_cooldown ---
write("config/settings.py", '''\
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    base_url: str = "https://auth.example.test"
    dev_base_url: str = "https://kestrel-dev.example.test"

    api_key: str
    qa_email: str
    qa_password: str

    auth_code_cooldown_seconds: int = 60
    default_timeout: float = 15.0

    expect_cooldown: bool = False


settings = Settings()
''')

# --- conftest.py: пробрасываем expect_cooldown ---
write("tests/conftest.py", '''\
import uuid

import pytest

from clients.auth_client import AuthClient
from config.settings import settings


@pytest.fixture(scope="session")
def auth_client():
    client = AuthClient()
    yield client
    client.close()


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
    return settings.expect_cooldown


@pytest.fixture
def unique_email() -> str:
    return f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"


@pytest.fixture
def unique_phone() -> str:
    tail = uuid.uuid4().int % 10_000_000
    return f"+7999{tail:07d}"
''')

# --- cooldown tests: skip, если фикс не выкачен ---
write("tests/functional/test_cooldown.py", '''\
import time
import uuid

import pytest


pytestmark = pytest.mark.functional


def _skip_if_not_deployed(expect_cooldown: bool) -> None:
    if not expect_cooldown:
        pytest.skip("cooldown не выкачен на стенд (EXPECT_COOLDOWN=false)")


def test_second_request_within_cooldown_returns_429(
    auth_client, unique_email, cooldown, expect_cooldown
):
    _skip_if_not_deployed(expect_cooldown)
    if cooldown <= 0:
        pytest.skip("cooldown disabled (AUTH_CODE_COOLDOWN_SECONDS=0)")

    first = auth_client.post_code(unique_email)
    assert first.status_code == 200, first.text

    second = auth_client.post_code(unique_email)
    assert second.status_code == 429, second.text

    body = second.json()
    assert "detail" in body or "message" in body


@pytest.mark.slow
def test_request_after_cooldown_returns_200(
    auth_client, unique_email, cooldown, expect_cooldown
):
    _skip_if_not_deployed(expect_cooldown)
    if cooldown <= 0:
        pytest.skip("cooldown disabled")

    auth_client.post_code(unique_email)
    time.sleep(cooldown + 1)

    resp = auth_client.post_code(unique_email)
    assert resp.status_code == 200, resp.text


def test_different_emails_do_not_block_each_other(
    auth_client, cooldown, expect_cooldown
):
    _skip_if_not_deployed(expect_cooldown)
    if cooldown <= 0:
        pytest.skip("cooldown disabled")

    first_email = f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"
    second_email = f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"

    r1 = auth_client.post_code(first_email)
    r2 = auth_client.post_code(second_email)

    assert r1.status_code == 200, r1.text
    assert r2.status_code == 200, r2.text
''')

print("done")