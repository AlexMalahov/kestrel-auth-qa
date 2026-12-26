import pytest


@pytest.mark.negative
@pytest.mark.skip(reason="Требуется выключенный SMTP или управляемая заглушка")
def test_post_code_returns_503_when_smtp_down(auth_client, qa_email):
    resp = auth_client.post_code(qa_email)
    assert resp.status_code == 503, resp.text

    body = resp.json()
    detail = (body.get("detail") or "").lower()
    assert "smtp" not in detail
    assert "auth" not in detail
