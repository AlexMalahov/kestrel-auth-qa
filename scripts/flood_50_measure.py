"""Замер времени обработки 50 параллельных запросов на один email."""
import concurrent.futures
import sys
import time
import uuid
from pathlib import Path

import httpx

# Чтобы скрипт видел пакеты clients/ и config/ из корня проекта
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from clients import AuthClient  # noqa: E402


def safe_post(client, email: str):
    try:
        return client.post_code(email).status_code
    except httpx.ReadTimeout:
        return "TIMEOUT"


def main() -> None:
    client = AuthClient()
    client._client.timeout = httpx.Timeout(120.0)

    email = f"qa+{uuid.uuid4().hex[:12]}@yandex.ru"
    targets = [email] * 50

    t0 = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(lambda e: safe_post(client, e), targets))
    t1 = time.perf_counter()

    wall = t1 - t0
    print(f"wall_time: {wall:.2f}s")
    print(f"200: {results.count(200)}, 500: {results.count(500)}, timeout: {results.count('TIMEOUT')}")
    print(f"approx per-request: {wall / 50:.2f}s")

    client.close()


if __name__ == "__main__":
    main()