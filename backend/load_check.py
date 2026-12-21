"""Ensaio local simples. Execute somente com a demonstração sintética."""

from concurrent.futures import ThreadPoolExecutor
from statistics import quantiles
from time import perf_counter

import httpx


def read(client):
    start = perf_counter()
    result = client.get("/api/metrics")
    result.raise_for_status()
    assert result.json()["total"] == 90
    return perf_counter() - start


if __name__ == "__main__":
    with httpx.Client(
        base_url="http://127.0.0.1:8000",
        trust_env=False,
        headers={"X-Dashjus": "1"},
        timeout=15,
    ) as client:
        client.post("/api/demo/gestor").raise_for_status()
        try:
            with ThreadPoolExecutor(max_workers=8) as pool:
                times = list(pool.map(read, [client] * 80))
            print(
                len(times),
                "consultas, p95 (ms)",
                round(quantiles(times, n=100)[94] * 1000),
            )
        finally:
            client.post("/api/logout").raise_for_status()
