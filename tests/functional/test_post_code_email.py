import pytest


@pytest.mark.functional
def test_post_code_email_returns_200(auth_client, qa_email):
    resp = auth_client.post_code(qa_email)
    assert resp.status_code in (200, 429), resp.text

    if resp.status_code == 200:
        body = resp.json()
        assert "message" in body


@pytest.mark.functional
def test_post_code_email_response_has_message(auth_client, qa_email):
    resp = auth_client.post_code(qa_email)
    if resp.status_code == 429:
        pytest.skip("cooldown active, skipping message check")
    assert resp.status_code == 200, resp.text
    assert "message" in resp.json()
