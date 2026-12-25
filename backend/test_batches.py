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
    assert operator.get("/api/admin").json()["reviewPlan"]["days"] == 0
    assert (
        operator.post(
            "/api/municipality/review",
            json={"team": "Equipe gestora", "days": 1, "version": 0},
        ).status_code
        == 403
    )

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


def test_review_plan(monkeypatch):
    route = "/api/municipality/review"
    data = {"team": "Assistência farmacêutica", "days": 7, "version": 0}
    demo = login("gestor")
    assert demo.get("/api/admin").json()["reviewPlan"] is None
    assert demo.post(route, json=data).status_code == 403
    monkeypatch.setenv("DJ_MODE", "protected")
    admin, actor = protected_client("gestor")
    other, _ = protected_client("gestor2")
    patient, _ = protected_client("paciente")
    assert patient.post(route, json=data).status_code == 403
    with engine.connect() as c:
        monkeypatch.setitem(app.dependency_overrides, db, lambda: c)
        for fields in [
            {"city": 2},
            {"days": -1},
            {"days": 366},
            {"days": True},
            {"team": "Nome pessoal"},
        ]:
            assert admin.post(route, json={**data, **fields}).status_code == 422
        assert admin.post(route, json=data).json()["due"] is None
        assert admin.post(route, json=data).status_code == 409
        assert other.get("/api/admin").json()["reviewPlan"]["days"] == 0
        c.execute(
            text("""
            insert into import_batch(city,actor,status,inserted,created_at,fingerprint)
            values (1,:actor,'accepted',1,'2026-01-01 02:30+00',decode(repeat('01',32),'hex')),
                   (1,:actor,'invalid',0,'2026-01-03 03:00+00',null)
        """),
            {"actor": actor},
        )
        state = admin.get("/api/admin").json()
        assert state["reviewPlan"]["due"] == "2026-01-07"
        assert state["reviewPlan"]["team"] == data["team"]
        assert any("Plano de conferência" in row["event"] for row in state["events"])
        assert (
            admin.post(route, json={**data, "version": 1, "days": 0}).json()["due"]
            is None
        )
        c.rollback()


def test_analytics_release_by_month_demand_and_city(monkeypatch):
    from datetime import date

    from imports import import_demo

    monkeypatch.setenv("DJ_MODE", "protected")
    # Uma conta exclusiva mantém a cota de exportação independente das outras jornadas.
    admin, _ = protected_client("gestor")
    account = admin.post(
        "/api/accounts", json={"handle": "indicadores", "role": "gestor"}
    )
    assert account.status_code == 201
    assert admin.post(
        f"/api/accounts/{account.json()['id']}/import", json={"allowed": True}
    ).is_success
    manager, actor = protected_client("indicadores")
    _, other_actor = protected_client("gestor2")
    patient, _ = protected_client("paciente")

    def export_csv():
        response = manager.get("/api/exports/csv")
        assert response.status_code == 200
        return response.content

    def record(person, number, **extra):
        return {
            "processo_id": number,
            "paciente_id": person,
            "idade": 18 + person,
            "paciente": f"Sintético {person}",
            **extra,
        }

    with engine.connect() as conn:
        monkeypatch.setitem(app.dependency_overrides, db, lambda: conn)
        before = manager.get("/api/metrics").json()
        csv = export_csv()
        assert before["total"] == 90
        first = sample(
            *(record(i, 200 + i) for i in range(1, 5)),
            record(1, 205),
            record(5, 206, data_ajuizamento=date(2025, 2, 1)),
            record(5, 207, tipo_demanda="Cirurgia", item_demandado="Cirurgia B"),
        )
        assert import_demo(conn, first, actor) == 7
        assert (
            import_demo(
                conn, sample(record(31, 208, municipio="Vale Azul")), other_actor
            )
            == 1
        )
        assert manager.get("/api/metrics").json() == before
        assert export_csv() == csv
        assert patient.get("/api/pdf/201").status_code == 200
        assert patient.get("/api/pdf/202").status_code == 404
        assert (
            manager.post("/api/cases/search", json={"query": "#201"}).json()["total"]
            == 1
        )
        assert import_demo(conn, sample(record(5, 209)), actor) == 1
        after = manager.get("/api/metrics").json()
        assert after["total"] == 96
        assert after["custo"] == before["custo"] + 60
        assert export_csv() != csv
        assert conn.exec_driver_sql(
            "select id from claim where not analytics_ready order by id"
        ).scalars().all() == [206, 207, 208]
        assert import_demo(conn, sample(record(6, 210)), actor) == 1
        assert manager.get("/api/metrics").json() == after
        assert (
            conn.scalar(
                text(
                    "select count(*) from audit where actor=:actor and event='Atualização dos indicadores por lote'"
                ),
                {"actor": actor},
            )
            == 1
        )
        conn.rollback()
