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
    assert c.get("/api/metrics?end=2025-01-02").json() == {"protected": True}
    assert c.get("/api/metrics?demand=Exame").json()["total"] == 30


def test_csrf():
    assert TestClient(app).post("/api/demo/gestor").status_code == 403
