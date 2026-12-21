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


def test_municipal_delegation(monkeypatch):
    monkeypatch.setenv("DJ_MODE", "protected")
    admin, own = protected_client("gestor")
    foreign, _ = protected_client("gestor2")
    form = {"handle": "delegado", "role": "gestor"}
    assert (
        admin.post("/api/accounts", json={**form, "municipal_admin": True}).status_code
        == 422
    )
    assert admin.post("/api/accounts", json=form).status_code == 201
    delegate, actor = protected_client("delegado")
    state = delegate.get("/api/admin").json()
    assert not state["events"]
    assert not state["accounts"] and not state["editable"] and not state["canImport"]
    assert delegate.post("/api/accounts", json=form).status_code == 403
    route = f"/api/accounts/{actor}/import"
    permission = {"allowed": True}
    assert delegate.post(route, json=permission).status_code == 403
    assert foreign.post(route, json=permission).status_code == 404
    assert admin.post(f"/api/accounts/{own}/import", json=permission).status_code == 403
    patient = next(
        a["id"]
        for a in admin.get("/api/admin").json()["accounts"]
        if a["role"] == "paciente"
    )
    assert (
        admin.post(f"/api/accounts/{patient}/import", json=permission).status_code
        == 404
    )
    assert delegate.get("/api/imports/template").status_code == 403
    assert admin.post(route, json=permission).is_success
    assert delegate.get("/api/imports/template").is_success
    assert not delegate.get("/api/admin").json()["events"]
    assert delegate.post("/api/accounts", json=form).status_code == 403
    assert (
        delegate.post(
            "/api/imports", content=b"bad", headers={"Content-Type": MIME}
        ).status_code
        == 422
    )
    assert admin.post(route, json={"allowed": False}).is_success
    assert (
        delegate.post(
            "/api/imports", content=b"bad", headers={"Content-Type": MIME}
        ).status_code
        == 403
    )
    assert admin.post(route, json=permission).is_success
    assert admin.post(f"/api/accounts/{actor}", json={"active": False}).is_success
    assert delegate.get("/api/admin").status_code == 401
    assert admin.post(route, json=permission).status_code == 404
    assert admin.post(f"/api/accounts/{actor}", json={"active": True}).is_success
    fresh, _ = protected_client("delegado")
    assert not fresh.get("/api/admin").json()["canImport"]
    events = admin.get("/api/admin").json()["events"]
    assert any(e["event"] == f"Importação revogada #{actor}" for e in events)
