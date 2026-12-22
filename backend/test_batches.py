from hashlib import sha256

from sqlalchemy import text

from api import app, db
from batches import MIME
from database import engine
from test_api import login
from test_imports import sample
from test_limits import protected_client

HISTORY = "/api/imports/history"


def test_scoped_history_and_review(monkeypatch):
    assert login("gestor").get(HISTORY).status_code == 403
    monkeypatch.setenv("DJ_MODE", "protected")
    admin, owner = protected_client("gestor")
    other, _ = protected_client("gestor2")
    patient, _ = protected_client("paciente")
    assert patient.get(HISTORY).status_code == 403
    user = admin.post("/api/accounts", json={"role": "gestor", "handle": "lotes"})
    actor = user.json()["id"]
    operator, _ = protected_client("lotes")
    assert operator.get(HISTORY).status_code == 403
    grant = f"/api/accounts/{actor}/import"
    assert admin.post(grant, json={"allowed": True}).is_success

    def send(data):
        return operator.post(
            "/api/imports", content=data, headers={"Content-Type": MIME}
        )

    # Mantém a base de indicadores inalterada para os demais testes.
    with engine.connect() as c:
        monkeypatch.setitem(app.dependency_overrides, db, lambda: c)
        data = sample({})
        assert send(data).status_code == 201
        assert (
            send(sample({"processo_id": 201}, {"processo_id": 200})).status_code == 409
        )
        assert send(b"invalid").status_code == 422
        assert send(sample({"municipio": "Vale Azul"})).status_code == 403
        assert c.scalar(text("select count(*) from claim where id>=200")) == 1
        items = operator.get(HISTORY).json()["items"]
        assert [(r["status"], r["inserted"]) for r in items] == [
            ("scope", 0),
            ("invalid", 0),
            ("duplicate", 0),
            ("accepted", 1),
        ]
        assert all(
            r["own"] and "fingerprint" not in r and "actor" not in r for r in items
        )
        batch = items[-1]["id"]
        assert (
            c.scalar(
                text("select fingerprint from import_batch where id=:id"), {"id": batch}
            )
            == sha256(data).digest()
        )
        assert batch not in other.get(HISTORY).text
        assert batch in admin.get(HISTORY).text
        route = f"/api/imports/{batch}/reviews"
        review = {"confirmed": True, "note": "Amostra conferida."}
        assert other.post(route, json=review).status_code == 404
        assert operator.post(route, json=review).status_code == 403
        assert (
            admin.post(route.replace(batch, items[0]["id"]), json=review).status_code
            == 404
        )
        for invalid in [
            {"confirmed": False},
            {"confirmed": 1},
            {"note": " " * 20},
            {"note": "x" * 2001},
        ]:
            assert admin.post(route, json={**review, **invalid}).status_code == 422
        for note in ["Primeira revisão.", "Nova revisão municipal."]:
            assert admin.post(route, json={**review, "note": note}).status_code == 201
        assert (
            c.scalar(
                text("select count(*) from batch_review where batch=:id"), {"id": batch}
            )
            == 2
        )
        assert note in admin.get(HISTORY).text
        assert note not in operator.get(HISTORY).text
        assert operator.get(HISTORY).json()["items"][-1]["reviewed_at"]
        assert note not in admin.get("/api/admin").text
        assert (
            c.scalar(
                text("select count(*) from audit where event=:event"),
                {"event": f"Conferência do lote {batch}"},
            )
            == 2
        )
        c.execute(
            text("""insert into import_batch(city,actor,status,inserted)
            select 1,:owner,'invalid',0 from generate_series(1,12)"""),
            {"owner": owner},
        )
        page = admin.get(HISTORY).json()
        assert page["more"] and len(page["items"]) == 10
        cursor = page["items"][-1]["id"]
        assert batch in admin.get(HISTORY, params={"before": cursor}).text
        assert operator.get(HISTORY, params={"before": cursor}).json()["items"] == []
        assert len(operator.get(HISTORY).json()["items"]) == 4
        assert admin.post(grant, json={"allowed": False}).is_success
        assert operator.get(HISTORY).status_code == 403
        c.rollback()
