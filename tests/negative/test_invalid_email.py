import pytest


@pytest.mark.negative
@pytest.mark.parametrize(
    "user_data",
    [
        "not-an-email",
        "user@",
        "@example.com",
        "a b c@example.com",
    ],
)
def test_post_code_with_invalid_user_data(auth_client, user_data):
    resp = auth_client.post_code(user_data)
    assert resp.status_code in (200, 422), resp.text


@pytest.mark.negative
@pytest.mark.xfail(
    reason="known bug TASK-5439: empty user_data returns 500 instead of 422",
    strict=False,
)
def test_post_code_with_empty_user_data_should_not_500(auth_client):
    """Регресс: пустой user_data не должен приводить к 500.

    Ожидаем 422 (или 400), фактически наблюдаем 500 — известный баг.
    """
    resp = auth_client.post_code("")
    assert resp.status_code in (200, 400, 422), (
        f"empty user_data should not cause 500, got {resp.status_code}: {resp.text}"
    )


@pytest.mark.negative
def test_post_code_with_whitespace_user_data_should_not_500(auth_client):
    """Регресс: строка из пробелов не должна валить сервис."""
    resp = auth_client.post_code("   ")
    assert resp.status_code in (200, 400, 422), (
        f"whitespace user_data should not cause 500, got {resp.status_code}: {resp.text}"
    )