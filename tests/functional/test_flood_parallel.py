"""Flood-тесты: параллельные запросы на один и тот же email.

После выката TASK-5439 (30.09.2026):
- SMTP не блокирует event loop;
- окно cooldown 10 секунд, захват атомарный через SET NX;
- 503 — отказ почтового провайдера, не регресс.
"""

import concurrent.futures
import time
import uuid

import httpx
import pytest


pytestmark = pytest.mark.functional


# Домен с MX-записью: см. комментарий в tests/conftest.py.
TEST_EMAIL_DOMAIN = "yandex.ru"


def _post_safe(client, email: str) -> int | str:
    try:
        r = client.post_code(email)
        return r.status_code
    except httpx.ReadTimeout:
        return "TIMEOUT"
    except Exception as exc:
        return f"ERR:{type(exc).__name__}"


def _skip_if_not_deployed(expect_cooldown: bool) -> None:
    if not expect_cooldown:
        pytest.skip("cooldown не выкачен на стенд (EXPECT_COOLDOWN=false)")


def test_flood_10_parallel_one_email_cooldown(
    auth_client, cooldown, expect_cooldown
):
    """10 параллельных на один email → ровно 1×200 + 9×429."""
    _skip_if_not_deployed(expect_cooldown)
    if cooldown <= 0:
        pytest.skip("cooldown disabled (AUTH_CODE_COOLDOWN_SECONDS=0)")

    email = f"qa+{uuid.uuid4().hex[:12]}@{TEST_EMAIL_DOMAIN}"
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda _: _post_safe(auth_client, email), range(10)))

    ok = results.count(200)
    throttled = results.count(429)
    other = [r for r in results if r not in (200, 429)]
    assert not other, f"unexpected statuses: {results}"
    assert ok == 1, f"expected one 200, got {ok}: {results}"
    assert throttled == 9, f"expected nine 429, got {throttled}: {results}"


def test_flood_10_parallel_different_emails(auth_client):
    """10 параллельных на разные email → ни одного 500.

    Допустимы 200 (успех) и 503 (провайдер ограничил отправку).
    500 — всегда дефект сервиса.
    """
    emails = [
        f"qa+{uuid.uuid4().hex[:12]}@{TEST_EMAIL_DOMAIN}" for _ in range(10)
    ]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda e: _post_safe(auth_client, e), emails))

    errors_500 = results.count(500)
    assert errors_500 == 0, f"got {errors_500} x 500 out of 10: {results}"

    allowed = [r for r in results if r in (200, 503)]
    assert len(allowed) == 10, f"unexpected statuses: {results}"


@pytest.mark.slow
def test_flood_50_parallel_same_email_no_timeout(auth_client):
    """50 параллельных на один email: ни таймаутов, ни 500, ни деградации.

    До фикса SMTP блокировал event loop — запросы шли в очередь.
    Добавлен time-threshold: без деградации 50 запросов должны уложиться
    в разумное время (SMTP вынесен в пул потоков).
    """
    email = f"qa+{uuid.uuid4().hex[:12]}@{TEST_EMAIL_DOMAIN}"
    started = time.monotonic()

    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(lambda _: _post_safe(auth_client, email), range(50)))

    elapsed = time.monotonic() - started

    timeouts = results.count("TIMEOUT")
    errors_500 = results.count(500)

    assert timeouts == 0, f"got {timeouts} timeouts out of 50: {results}"
    assert errors_500 == 0, f"got {errors_500} x 500 out of 50: {results}"

    # Порог: 50 запросов при атомарном окне должны уложиться заметно быстрее,
    # чем при блокирующем SMTP. Ориентир — не более 30 секунд.
    assert elapsed < 30.0, (
        f"50 parallel requests took {elapsed:.2f}s — possible event loop degradation"
    )