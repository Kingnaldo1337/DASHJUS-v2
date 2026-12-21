from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from secrets import token_urlsafe

from fastapi.testclient import TestClient
from sqlalchemy import text

from api import app
from batches import MIME
from database import engine


def protected_client(handle):
    token = token_urlsafe()
    with engine.begin() as c:
        actor = c.scalar(
            text("""
            insert into session(token,actor,expires,secure_mode)
            select :token,id,now()+interval '30 minutes',true from account
            where handle=:handle returning actor
        """),
            {"token": sha256(token.encode()).hexdigest(), "handle": handle},
        )
    client = TestClient(app, headers={"X-Dashjus": "1"})
    client.cookies.set("dj", token)
    return client, actor


def test_concurrent_limits(monkeypatch):
    monkeypatch.setenv("DJ_MODE", "protected")
    first, actor = protected_client("gestor2")
    second, _ = protected_client("gestor2")
    other, _ = protected_client("gestor")

    def invalid(client):
        return client.post(
            "/api/imports", content=b"invalid", headers={"Content-Type": MIME}
        )

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(invalid, [first, second] * 4))
    assert sorted(r.status_code for r in results) == [422] * 5 + [429] * 3
    blocked = invalid(first)
    assert blocked.status_code == 429
    assert 1 <= int(blocked.headers["Retry-After"]) <= 300
    assert invalid(other).status_code == 422
    assert first.get("/api/imports/template").is_success
    assert first.get("/api/metrics").is_success
    with engine.begin() as c:
        c.execute(
            text(
                "update throttle set expires=now()-interval '1 second' where bucket=:bucket"
            ),
            {"bucket": f"op:import:{actor}"},
        )
    assert invalid(second).status_code == 422
    for client in (first, second, other):
        assert client.post("/api/logout").is_success
        assert invalid(client).status_code == 401
