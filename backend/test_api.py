from fastapi.testclient import TestClient

from api import app


def login(handle):
    c = TestClient(app, headers={"X-Dashjus": "1"})
    assert c.post("/api/demo/" + handle).status_code == 200
    return c


def test_scope():
    c = login("paciente")
    assert {r["id"] for r in c.get("/api/home").json()["claims"]} == {1, 61, 121}
    assert c.get("/api/pdf/1").content.startswith(b"%PDF")
    assert c.get("/api/pdf/2").status_code == 404
    for route in ["metrics", "admin"]:
        assert c.get("/api/" + route).status_code == 403
    assert c.post("/api/feedback", json={"rating": 4}).is_success
    assert c.post("/api/logout").is_success
    assert c.get("/api/home").status_code == 401


def test_manager():
    c = login("gestor")
    assert c.get("/api/pdf/31").status_code == 404
    assert login("gestor2").get("/api/pdf/1").status_code == 404
    assert c.get("/api/admin").is_success
    d = c.get("/api/metrics").json()
    assert (d["total"], d["pacientes"], d["julgados"]) == (90, 30, 54)
    assert round(d["procedencia"], 2) == 33.33
    assert float(d["tempo"]) == 74.6
    from database import engine

    with engine.connect() as conn:
        raw = conn.exec_driver_sql(
            "select 100.0*avg(granted::int) from projection join claim k on k.id=claim_id join person p on p.id=k.patient where p.city=1"
        ).scalar_one()
        assert round(float(raw), 3) == 3.333
    assert d["liminar"] is None and "liminar" in d["suppressed"]
    assert "integral" not in d and "parcial" not in d
    assert c.get("/api/metrics?end=2025-01-02").json() == {"protected": True}
    assert c.get("/api/metrics?demand=Exame").json()["total"] == 30


def test_csrf():
    assert TestClient(app).post("/api/demo/gestor").status_code == 403


def otp_clock(monkeypatch):
    from datetime import datetime, timezone
    from unittest.mock import Mock

    clock = Mock()
    clock.now.return_value = datetime(2025, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    monkeypatch.setattr("access.datetime", clock)
    return clock


def test_mfa(monkeypatch):
    from datetime import timedelta
    from secrets import token_urlsafe

    from pyotp import TOTP, random_base32

    from access import engine, issue, text

    clock = otp_clock(monkeypatch)
    c = login("paciente2")
    monkeypatch.setenv("DJ_MODE", "protected")
    assert c.get("/api/home").status_code == 401
    assert c.post("/api/demo/gestor").status_code == 404
    with engine.begin() as conn:
        conn.execute(
            text(
                "delete from throttle where bucket in ('account:paciente2','ip:testclient')"
            )
        )
    secret = random_base32()
    args = {
        "handle": "paciente2",
        "password": token_urlsafe(25),
        "code": TOTP(secret).at(clock.now.return_value),
    }
    invite = issue("paciente2")
    payload = {**args, "secret": secret, "invitation": invite}
    assert c.post("/api/enroll", json=payload).status_code == 200
    assert c.get("/api/home").json()["role"] == "paciente"
    assert c.post("/api/enroll", json=payload).status_code == 401
    assert c.post("/api/login", json=args).status_code == 401
    # O próximo segundo inicia outra janela TOTP. Preservar o last_step real.
    clock.now.return_value += timedelta(seconds=1)
    args["code"] = TOTP(secret).at(clock.now.return_value)
    assert c.post("/api/login", json=args).status_code == 200
    assert (
        c.post("/api/login", json={**args, "password": token_urlsafe()}).status_code
        == 401
    )
    assert c.post("/api/login", json=args).status_code == 429


def test_history():
    c = login("paciente")
    assert c.get("/api/history/2").status_code == 404
    assert [x["track"] for x in c.get("/api/history/1").json()] == [
        "Justiça",
        "Justiça",
        "Justiça",
        "Saúde",
    ]
    d = login("gestor").get("/api/metrics").json()
    assert d["courts"] == {"Justiça Federal": 15, "Justiça Estadual": 15}
    assert d["geography"] == {"Vila Aurora": 90}
    assert sum(d["monthlyCost"].values()) == d["custo"]


def test_jurisdiction():
    from jurisdiction import jurisdiction

    for year, threshold in [(2024, 296520), (2025, 318780), (2026, 340410)]:
        assert jurisdiction("Não incorporado", "", threshold, year) == "Justiça Federal"
        assert (
            jurisdiction("Não incorporado", "", threshold - 1, year)
            == "Justiça Estadual"
        )
    assert jurisdiction("Não incorporado", "", 999999, 2027) == "Não classificada"
    assert jurisdiction("CEAF", "1A", 1, 2025) == "Justiça Federal"


def test_complementary():
    from distributions import publishable

    assert publishable([("a", 120, 4), ("b", 130, 6), ("c", 100, 7)]) == {"c": 100}
    assert publishable([("a", 2, 2), ("b", 1, 1), ("c", 5, 5)]) == {"c": 5}
    assert publishable([("a", 5, 5), ("b", 5, 5)]) == {"a": 5, "b": 5}


def test_management(monkeypatch):
    from secrets import token_urlsafe

    from pyotp import TOTP, random_base32

    from access import issue

    c = login("gestor")
    form = {"handle": "testeab", "role": "paciente", "patient": 3}
    assert c.post("/api/accounts", json=form).status_code == 403
    monkeypatch.setenv("DJ_MODE", "protected")
    secret = random_base32()
    clock = otp_clock(monkeypatch)
    token = issue("gestor")
    assert c.post(
        "/api/enroll",
        json={
            "handle": "gestor",
            "password": token_urlsafe(20),
            "code": TOTP(secret).at(clock.now.return_value),
            "secret": secret,
            "invitation": token,
        },
    ).is_success
    full = c.get("/api/metrics").json()
    for query in (
        "end=2025-05-03",
        "end=2025-05-04",
        "start=2025-05-02",
        "start=2025-01-01&end=2025-05-31&demand=Exame",
    ):
        assert c.get("/api/metrics?" + query).json() == {
            "protected": True,
            "periodRestricted": True,
        }
    may = c.get("/api/metrics?start=2025-05-01&end=2025-05-31").json()
    assert may["total"] == full["months"]["2025-05"]
    assert may["custo"] == full["monthlyCost"]["2025-05"]
    assert full["social"]["sus_only"] == 18 and full["sex"]["Feminino"] == 15
    for query in (
        "min_age=20",
        "max_age=47",
        "min_age=21",
        "min_age=40&max_age=49",
        "min_age=20&max_age=39&demand=Exame",
    ):
        assert c.get("/api/metrics?" + query).json() == {
            "protected": True,
            "ageRestricted": True,
        }
        for kind in ("csv", "xlsx"):
            assert c.get(f"/api/exports/{kind}?{query}").status_code == 403
    ages = c.get("/api/metrics?min_age=20&max_age=39").json()
    assert ages["pacientes"] == 20 and ages["ages"] == full["ages"]
    assert ages["custo"] == 168075
    for query in (
        "min_age=20&max_age=39",
        "min_age=30&max_age=39",
        "demand=Exame",
        "urgent=true",
    ):
        subset = c.get("/api/metrics?" + query).json()
        assert subset["profileRestricted"] is True
        assert subset["sex"] == {} and subset["clinical"] is None
        assert subset["social"] == dict.fromkeys(full["social"])
        allowed = query == "demand=Exame"
        if allowed:
            assert subset["export"]["rows"] == [
                r for r in full["export"]["rows"] if r[1] == "Exame"
            ]
        else:
            assert subset["export"]["restricted"] is True
            assert not subset["export"]["rows"]
        for kind in ("csv", "xlsx"):
            download = c.get(f"/api/exports/{kind}?{query}")
            assert download.status_code == (200 if allowed else 403)
    assert c.get("/api/exports/csv?demand=Exame&min_age=20").status_code == 403
    assert c.post("/api/accounts", json={**form, "patient": 31}).status_code == 404
    res = c.post("/api/accounts", json=form)
    assert res.status_code == 201
    assert c.post("/api/accounts", json=form).status_code == 409
    target = res.json()["id"]
    own = next(a for a in c.get("/api/admin").json()["accounts"] if a["own"])
    assert (
        c.post("/api/accounts/" + str(own["id"]), json={"active": False}).status_code
        == 403
    )
    assert c.post("/api/accounts/" + str(target), json={"active": False}).is_success
    assert not next(
        a["active"] for a in c.get("/api/admin").json()["accounts"] if a["id"] == target
    )


def test_support():
    c = login("paciente")
    payload = {"category": "Sugestão", "description": "Exemplo fictício", "claim_id": 2}
    assert c.post("/api/tickets", json=payload).status_code == 404
    result = c.post("/api/tickets", json={**payload, "claim_id": 1})
    assert result.status_code == 201
    path = "/api/tickets/" + str(result.json()["id"])
    reply = {"status": "Planejado", "response": "Teste"}
    assert c.post(path, json=reply).status_code == 403
    assert login("gestor2").post(path, json=reply).status_code == 404
    assert not login("paciente2").get("/api/tickets").json()
    assert login("gestor").post(path, json=reply).is_success
    assert c.get("/api/tickets").json()[0]["response"] == "Teste"
    assert c.post("/api/usability", json={"answers": [5, 1] * 5}).json()["score"] == 100
    assert c.post("/api/usability", json={"answers": [1, 5] * 5}).json()["score"] == 0
    assert c.post("/api/usability", json={"answers": [1]}).status_code == 422


def test_security_headers():
    c = login("paciente")
    r = c.get("/api/home")
    assert "expires" in r.json()
    assert r.headers["cache-control"] == "no-store"
    assert c.post("/api/feedback", content=b"x" * 8200).status_code == 413
    assert (
        c.post(
            "/api/feedback",
            json={"rating": 4},
            headers={"sec-fetch-site": "cross-site"},
        ).status_code
        == 403
    )


def test_filters():
    c = login("gestor")
    assert c.get("/api/metrics?urgent=true").json()["total"] == 21
    assert (
        c.get("/api/metrics?outcome=Acordo&outcome=Improcedente").json()["total"] == 36
    )
    assert c.get("/api/metrics?outcome=Acordo&demand=Exame").json() == {
        "protected": True
    }
    assert c.get("/api/metrics?min_age=45&max_age=22").status_code == 422
    assert c.get("/api/metrics?component=CEAF").json()["total"] == 15
    assert c.get("/api/metrics?outcome=Acordo").json()["procedencia"] is None
    assert c.get("/api/metrics?city=2").status_code == 422


def test_demo_import_denied():
    c = login("gestor")
    assert c.get("/api/imports/template").status_code == 403
    assert (
        c.post(
            "/api/imports",
            content=b"bad",
            headers={"content-type": "application/octet-stream"},
        ).status_code
        == 403
    )


def test_cost_distributions():
    c = login("gestor")
    d = c.get("/api/metrics").json()
    assert d["idade_media"] == 33.5
    assert sum(b["people"] for b in d["patientCosts"].values()) == 30
    assert sum(b["cost"] for b in d["patientCosts"].values()) == float(d["custo"])
    assert d["quartiles"]["Exame"]["cases"] == 30
    filtered = c.get("/api/metrics?demand=Exame").json()
    assert list(filtered["quartiles"]) == ["Exame"]
    assert c.get("/api/metrics?min_age=48").json() == {"protected": True}


def test_small_complement():
    c = login("gestor")
    metrics = c.get("/api/metrics?min_age=19&max_age=24").json()
    assert metrics["pacientes"] == 6
    assert metrics["urgentes"] is None
    assert metrics["procedencia"] is None
    assert "procedencia" in metrics["suppressed"]
    empty = c.get("/api/metrics?outcome=Acordo").json()
    assert empty["procedencia"] is None and "procedencia" not in empty["suppressed"]


def test_tracking_cards():
    d = login("gestor").get("/api/metrics").json()
    assert (d["started"], d["late"]) == (54, 47)
    assert d["continuous"] is None and "continuous" in d["suppressed"]
    assert d["justiceStages"]["Sentença"] == 58
    assert d["careStages"]["Ordem recebida"] == 10


def test_pharmacy():
    c = login("gestor")
    d = c.get("/api/metrics?demand=Medicamento").json()["pharmacy"]
    assert d["total"] == 30 and d["rename"] == 50
    assert d["dispensing"] == {"A avaliar": 15, "Estado": 15}
    assert d["annual"] > d["claimValue"] > 0
    assert d["maxPrice"] > d["minPrice"] > 0
    assert c.get("/api/metrics?demand=Exame").json()["pharmacy"] is None
    assert c.get("/api/metrics?max_age=30").json()["pharmacy"] is None


def test_session_committed_before_response():
    import asyncio
    from hashlib import sha256
    from http.cookies import SimpleCookie

    from sqlalchemy import text

    from database import engine

    async def send(message):
        if message["type"] == "http.response.start":
            assert message["status"] == 200
            cookie = SimpleCookie(dict(message["headers"])[b"set-cookie"].decode())
            digest = sha256(cookie["dj"].value.encode()).hexdigest()
            with engine.connect() as conn:
                assert (
                    conn.execute(
                        text("select count(*) from session where token=:token"),
                        {"token": digest},
                    ).scalar()
                    == 1
                )

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    asyncio.run(
        app(
            {
                "type": "http",
                "asgi": {"version": "3.0", "spec_version": "2.4"},
                "path": "/api/demo/gestor",
                "method": "POST",
                "scheme": "http",
                "query_string": b"",
                "headers": [
                    (b"host", b"testserver"),
                    (b"x-dashjus", b"1"),
                    (b"content-length", b"0"),
                ],
            },
            receive,
            send,
        )
    )


def test_idle_timeout_and_absolute_cap():
    from hashlib import sha256

    from sqlalchemy import text

    from database import engine

    c = login("paciente")
    token = sha256(c.cookies["dj"].encode()).hexdigest()

    def age(sql):
        with engine.begin() as conn:
            conn.execute(
                text("update session set " + sql + " where token=:token"),
                {"token": token},
            )

    original = c.get("/api/home").json()
    assert original["deadline"] < original["expires"]
    age("idle_until=now()+interval '1 minute'")
    refreshed = c.get("/api/home").json()
    assert refreshed["deadline"] >= original["deadline"]
    assert refreshed["expires"] == original["expires"]
    age("expires=now()+interval '1 minute'")
    capped = c.get("/api/home").json()
    assert capped["deadline"] == capped["expires"]
    age("idle_until=now()-interval '1 second'")
    for route in ("home", "pdf/1"):
        assert c.get("/api/" + route).status_code == 401


def test_social_and_territory():
    manager = login("gestor")
    data = manager.get("/api/metrics").json()
    assert data["territory"] == {
        "name": "Vila Aurora",
        "uf": "PE",
        "region": "Nordeste",
    }
    assert login("gestor2").get("/api/metrics").json()["territory"] == {
        "name": "Vale Azul",
        "uf": "PR",
        "region": "Sul",
    }
    assert data["sex"] == {"Feminino": 15, "Masculino": 15}
    assert data["social"] == {
        "sex": 15,
        "sus_only": 18,
        "disability": 6,
        "rare": None,
        "low_income": 12,
    }
    small = manager.get("/api/metrics?max_age=27").json()
    assert small["pacientes"] == 9
    assert small["sex"] == {}
    assert all(n is None for n in small["social"].values())
    assert manager.get("/api/metrics?max_age=22").json() == {"protected": True}


def test_clinical_ranking_is_municipal_and_fixed():
    c = login("gestor")
    data = c.get("/api/metrics").json()
    # D reúne três pessoas. C, com seis, é a supressão complementar.
    assert list(data["clinical"].items()) == [("Condição A", 12), ("Condição B", 9)]
    for query in ["max_age=47", "min_age=20", "demand=Exame", "urgent=true"]:
        filtered = c.get("/api/metrics?" + query).json()
        assert filtered["clinical"] is None
    for handle in ("gestor", "paciente"):
        assert "Condição A" not in login(handle).get("/api/home").text


def test_chart_round_trips_and_empty_dimensions():
    from sqlalchemy import event

    from database import engine

    client = login("gestor")
    statements = []

    def record(_connection, _cursor, sql, *_args):
        statements.append(sql)

    event.listen(engine, "before_cursor_execute", record)
    try:
        data = client.get("/api/metrics").json()
    finally:
        event.remove(engine, "before_cursor_execute", record)
    assert len(statements) <= 15
    assert sum(data["demands"].values()) == data["total"]
    assert sum(data["demandCost"].values()) == data["custo"]
    assert sum(data["sex"].values()) == data["pacientes"]
    exams = client.get("/api/metrics?demand=Exame").json()
    assert exams["components"] == exams["courts"] == {}
    assert exams["geography"] == {"Vila Aurora": 30}


def test_manager_cases_are_paginated_and_scoped():
    manager = login("gestor")
    path = "/api/cases/search"
    assert manager.get("/api/home").json()["claims"] == []
    assert login("paciente").post(path, json={}).status_code == 403
    assert manager.post(path, json={"city": 2}).status_code == 422
    for invalid in [{"page": 0}, {"page": True}, {"query": "x" * 101}]:
        assert manager.post(path, json=invalid).status_code == 422
    seen = []
    for page in range(1, 10):
        result = manager.post(path, json={"page": page}).json()
        assert result["total"] == 90 and len(result["items"]) == 10
        seen.extend(r["id"] for r in result["items"])
    assert sorted(seen) == [i for i in range(1, 181) if (i - 1) % 60 < 30]
    assert manager.post(path, json={"page": 10}).status_code == 404
    for term in ["%", "_", "#31", "' OR 1=1"]:
        assert manager.post(path, json={"query": term}).json() == {
            "total": 0,
            "items": [],
        }
    assert manager.post(path, json={"query": "exAME c"}).json()["total"] == 30
    assert manager.post(path, json={"query": "#121", "ids_only": True}).json() == {
        "total": 1,
        "items": [{"id": 121}],
    }
    assert login("gestor2").post(path, json={"query": "#121"}).json()["total"] == 0


def test_missing_social_fields_are_not_negative_answers(monkeypatch):
    from api import db
    from database import engine

    client = login("gestor")
    with engine.connect() as conn:
        monkeypatch.setitem(app.dependency_overrides, db, lambda: conn)
        conn.exec_driver_sql("update person set sex=null, sus_only=null where id=1")
        partial = client.get("/api/metrics").json()
        assert partial["social"]["sex"] is None
        assert partial["social"]["sus_only"] is None
        assert partial["social"]["low_income"] == 12
        assert "Não informado" not in partial["sex"]
        assert client.get("/api/metrics?min_age=20").json()["social"]["sus_only"] == 17
        conn.rollback()


def test_search_phase_stages_and_order():
    client = login("gestor")

    def search(value):
        return client.post(
            "/api/cases/search", json={"query": value, "order": "number"}
        ).json()

    assert search("  SENTENCA  ") == search("Sentença")
    assert search("Sentença")["total"] >= 54
    assert search("análise técnica")["total"] > 0
    assert search("Vila Aurora")["total"] == 90
    assert search("Vale Azul")["total"] == 0
    assert [r["id"] for r in search("")["items"]] == list(range(1, 11))
    assert search("   🏥 ")["total"] == 0
    assert client.post("/api/cases/search", json={"order": "other"}).status_code == 422


def test_future_outcome_does_not_enter_metrics_or_cases(monkeypatch):
    from datetime import date

    from api import db
    from database import engine
    from imports import import_demo
    from test_imports import sample

    manager = login("gestor")
    with engine.connect() as conn:
        monkeypatch.setitem(app.dependency_overrides, db, lambda: conn)
        actor = conn.exec_driver_sql(
            "select id from account where handle='gestor'"
        ).scalar_one()
        import_demo(
            conn,
            sample({"data_ajuizamento": date(2025, 12, 30), "desfecho": "Procedente"}),
            actor,
        )
        row = manager.post("/api/cases/search", json={"query": "#200"}).json()["items"][
            0
        ]
        assert row["phase"] == "Conhecimento"
        assert row["outcome"] == "Em andamento"
        result = manager.get("/api/metrics").json()
        assert result["julgados"] == 54
        assert result["pendentes"] == 19
        assert manager.get("/api/metrics?outcome=Em%20andamento").json()["total"] == 19
        conn.rollback()


def test_monthly_suppression_before_period_selection():
    from datetime import date
    from types import SimpleNamespace
    from unittest.mock import Mock

    from api import period_allowed
    from filters import Filters

    c = Mock()
    c.execute.return_value.all.return_value = [
        ("2024-01", 7, 3),
        ("2024-02", 9, 6),
        ("2024-03", 12, 8),
    ]
    manager = SimpleNamespace(role="gestor", city=1, patient=None)
    assert not period_allowed(c, Filters(end=date(2024, 2, 28)), manager)
    c.execute.assert_not_called()
    assert Filters(end=date(2024, 2, 29)).full_months()
    assert not period_allowed(
        c, Filters(start=date(2024, 2, 1), end=date(2024, 2, 29)), manager
    )
    assert not period_allowed(c, Filters(start=date(2024, 2, 1)), manager)
    assert period_allowed(c, Filters(start=date(2024, 3, 1)), manager)


def test_daily_dates_remain_available_in_synthetic_demo():
    with login("gestor") as client:
        before, after = [
            client.get(f"/api/metrics?end=2025-05-0{day}").json() for day in (3, 4)
        ]
        assert before["pacientes"] == after["pacientes"] == 30
        assert after["total"] - before["total"] == 1
        assert after["custo"] - before["custo"] == 4695


def test_daily_age_limits_in_open_demo():
    with login("gestor") as client:
        full = client.get("/api/metrics").json()
        subset = client.get("/api/metrics?min_age=20").json()
        assert full["pacientes"] - subset["pacientes"] == 1
        assert full["custo"] - subset["custo"] == 7222.5
        assert "40" not in full["ages"] and subset["ages"]["40"] == 9


def test_age_range_protects_excluded_people():
    from types import SimpleNamespace
    from unittest.mock import Mock

    from api import age_range_allowed
    from filters import Filters

    manager = SimpleNamespace(role="gestor", city=1, patient=None)
    conn = Mock()
    # Duas faixas pequenas ficam ocultas sem supressão complementar.
    conn.execute.return_value.all.return_value = [
        ("10", 2, 1),
        ("20", 15, 9),
        ("30", 3, 2),
    ]
    assert not age_range_allowed(conn, Filters(min_age=20, max_age=29), manager)
    conn.execute.return_value.all.return_value = [
        ("10", 4, 3),
        ("20", 15, 9),
        ("30", 3, 2),
    ]
    assert age_range_allowed(conn, Filters(min_age=20, max_age=29), manager)
