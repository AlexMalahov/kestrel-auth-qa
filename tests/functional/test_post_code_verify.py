import pytest


@pytest.mark.functional
@pytest.mark.skip(reason="Требуются Access/Refresh токены после логина")
def test_post_code_verify_returns_200(auth_client):
    resp = auth_client.post_code_verify(access_token="", refresh_token="")
    assert resp.status_code == 200, resp.text
