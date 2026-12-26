import logging

import httpx

from config.settings import settings

logger = logging.getLogger(__name__)


class BaseClient:
    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or settings.base_url).rstrip("/")
        self._client = httpx.Client(
            base_url=self.base_url,
            timeout=httpx.Timeout(
                connect=5.0,
                read=settings.default_timeout,
                write=5.0,
                pool=5.0,
            ),
            transport=httpx.HTTPTransport(retries=2),
            event_hooks={
                "request": [self._log_request],
                "response": [self._log_response],
            },
        )

    @staticmethod
    def _log_request(request: httpx.Request) -> None:
        logger.debug("→ %s %s", request.method, request.url)

    @staticmethod
    def _log_response(response: httpx.Response) -> None:
        # ВАЖНО: response hook срабатывает до чтения тела.
        # Не трогаем response.text / .content / .json() здесь —
        # это вызовет httpx.ResponseNotRead.
        logger.debug(
            "← %s %s | content-type=%s",
            response.status_code,
            response.request.url,
            response.headers.get("content-type", "-"),
        )

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "BaseClient":
        return self

    def __exit__(self, *args) -> None:
        self.close()