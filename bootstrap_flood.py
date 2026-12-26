from pathlib import Path

ROOT = Path(__file__).parent


def write(rel_path: str, content: str) -> None:
    path = ROOT / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"written: {rel_path}")


write("tests/functional/test_flood_parallel.py", '''\
"""Flood-тесты: параллельные запросы на один и тот же email.

Проверяют:
- атомарность cooldown (после выката фикса);
- отсутствие таймаутов и 500 при наплыве (SMTP не блокирует event loop).
"""

import concurrent.futures
import uuid

import httpx
import pytest


pytestmark = pytest.mark.functional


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
    """10 параллельных запросов на один email -> 1 x 200 + 9 x 429.

    Работает только после выката фикса cooldown.
    """
    _skip_if_not_deployed(expect_cooldown)
    if cooldown <= 0:
        pytest.skip("cooldown disabled (AUTH_CODE_COOLDOWN_SECONDS=0)")

    email = f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda _: _post_safe(auth_client, email), range(10)))

    ok = results.count(200)
    throttled = results.count(429)
    other = [r for r in results if r not in (200, 429)]
    assert not other, f"unexpected statuses: {results}"
    assert ok == 1, f"expected one 200, got {ok}: {results}"
    assert throttled == 9, f"expected nine 429, got {throttled}: {results}"


def test_flood_10_parallel_different_emails(auth_client):
    """10 параллельных запросов на разные email не должны ломать сервис."""
    emails = [f"qa+{uuid.uuid4().hex[:12]}@yandex.ru" for _ in range(10)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda e: _post_safe(auth_client, e), emails))

    ok = results.count(200)
    assert ok == 10, f"expected 10x200, got: {results}"


@pytest.mark.slow
def test_flood_50_parallel_same_email_no_timeout(auth_client):
    """Наплыв 50 запросов на один email не должен приводить к таймаутам.

    До выката фикса SMTP шлёт письма синхронно в event loop,
    запросы встают в очередь и клиент ловит ReadTimeout.
    """
    email = f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(lambda _: _post_safe(auth_client, email), range(50)))

    timeouts = results.count("TIMEOUT")
    errors_500 = results.count(500)
    assert timeouts == 0, f"got {timeouts} timeouts out of 50: {results}"
    assert errors_500 == 0, f"got {errors_500} x 500 out of 50: {results}"
''')

print("done")