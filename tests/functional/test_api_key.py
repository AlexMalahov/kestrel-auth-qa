import pytest


@pytest.mark.functional
def test_post_code_without_api_key_returns_401_or_403(auth_client, qa_email):
    resp = auth_client.post_code(qa_email, with_api_key=False)
    assert resp.status_code in (401, 403), resp.text


@pytest.mark.functional
def test_post_code_with_api_key_not_401_or_403(auth_client, qa_email):
    resp = auth_client.post_code(qa_email, with_api_key=True)
    assert resp.status_code not in (401, 403), resp.text
    assert resp.status_code in (200, 429, 503), resp.text
