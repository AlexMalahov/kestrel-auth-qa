from enum import Enum

import httpx

from clients.base_client import BaseClient
from config.settings import settings


class AppType(str, Enum):
    KESTREL = "kestrel"
    PRISM = "prism"


class AuthClient(BaseClient):
    POST_CODE = "/v1/auth-kestrel/post-code"
    USER_CHECK_CODE = "/v1/auth-kestrel/user-check-code"
    POST_CODE_VERIFY = "/v1/auth-kestrel/post-code-verify"
    LOGIN = "/auth/auth-user/"

    def __init__(self, base_url: str | None = None, api_key: str | None = None) -> None:
        super().__init__(base_url=base_url)
        self.api_key = api_key or settings.api_key

    def _headers(self, *, with_api_key: bool = True, **extra: str) -> dict[str, str]:
        headers: dict[str, str] = {"Content-Type": "application/json", **extra}
        if with_api_key:
            headers["api_key"] = self.api_key
        return headers

    def post_code(
        self,
        user_data: str,
        app_type: AppType = AppType.KESTREL,
        *,
        with_api_key: bool = True,
    ) -> httpx.Response:
        return self._client.post(
            self.POST_CODE,
            json={"user_data": user_data, "app_type": app_type.value},
            headers=self._headers(with_api_key=with_api_key),
        )

    def user_check_code(self, user_data: str, code: str) -> httpx.Response:
        return self._client.post(
            self.USER_CHECK_CODE,
            json={"user_data": user_data, "code": code},
            headers=self._headers(),
        )

    def post_code_verify(self, access_token: str, refresh_token: str) -> httpx.Response:
        return self._client.post(
            self.POST_CODE_VERIFY,
            headers=self._headers(Access=access_token, Refresh=refresh_token),
        )

    def login(self, login: str, password: str, crm: bool = True) -> httpx.Response:
        # NB: login endpoint не принимает api_key по контракту бэка.
        return self._client.post(
            self.LOGIN,
            json={"login": login, "password": password, "crm": crm},
            headers=self._headers(with_api_key=False),
        )