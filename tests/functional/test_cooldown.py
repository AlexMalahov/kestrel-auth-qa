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
