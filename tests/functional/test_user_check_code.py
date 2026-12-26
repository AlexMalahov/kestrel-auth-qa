"""Тесты для POST /v1/auth-kestrel/user-check-code.

Проверяют валидацию входа и поведение на неверный код.
Успешный сценарий (реальный код из письма) — отдельно, требует доступа
к почтовому ящику или заглушке, поэтому пока не покрыт.
"""

import pytest

from clients.auth_client import AuthClient


pytestmark = pytest.mark.functional


INVALID_CODES = ["", "   ", "000000", "abc", "999999"]


@pytest.mark.parametrize("code", INVALID_CODES)
def test_user_check_code_with_invalid_code_for_valid_email(
    auth_client: AuthClient, unique_email: str, code: str
):
    """Неверный код не должен давать 500.

    Ожидаем 4xx (обычно 400/401/403/422) — сервис корректно отклоняет.
    """
    resp = auth_client.user_check_code(unique_email, code)
    assert resp.status_code < 500, (
        f"expected 4xx for invalid code '{code}', got {resp.status_code}: {resp.text}"
    )
    assert resp.status_code != 200, (
        f"invalid code '{code}' should not return 200: {resp.text}"
    )


@pytest.mark.parametrize(
    "user_data",
    [
        pytest.param(
            "",
            marks=pytest.mark.xfail(
                reason="known bug TASK-5439: empty user_data returns 500 instead of 422",
                strict=False,
            ),
        ),
        "   ",
        "not-an-email",
        "user@",
        "@example.com",
        "a b c@example.com",
    ],
)
def test_user_check_code_with_invalid_user_data(
    auth_client: AuthClient, user_data: str
):
    """Невалидный user_data → 422, не 500."""
    resp = auth_client.user_check_code(user_data, "123456")
    assert resp.status_code in (400, 422), (
        f"invalid user_data '{user_data}' should return 400/422, "
        f"got {resp.status_code}: {resp.text}"
    )

def test_user_check_code_without_user_data_returns_422(auth_client: AuthClient):
    """Отсутствие user_data → 422."""
    resp = auth_client._client.post(
        AuthClient.USER_CHECK_CODE,
        json={"code": "123456"},
        headers=auth_client._headers(),
    )
    assert resp.status_code == 422, (
        f"missing user_data should return 422, got {resp.status_code}: {resp.text}"
    )


def test_user_check_code_without_code_returns_422(auth_client: AuthClient):
    """Отсутствие code → 422."""
    resp = auth_client._client.post(
        AuthClient.USER_CHECK_CODE,
        json={"user_data": "qa@example.com"},
        headers=auth_client._headers(),
    )
    assert resp.status_code == 422, (
        f"missing code should return 422, got {resp.status_code}: {resp.text}"
    )


def test_user_check_code_without_api_key_returns_401_or_403(
    auth_client: AuthClient, unique_email: str
):
    """Без api_key метод должен отклонять запрос."""
    resp = auth_client._client.post(
        AuthClient.USER_CHECK_CODE,
        json={"user_data": unique_email, "code": "123456"},
        headers={"Content-Type": "application/json"},  # без api_key
    )
    assert resp.status_code in (401, 403), (
        f"missing api_key should return 401/403, got {resp.status_code}: {resp.text}"
    )