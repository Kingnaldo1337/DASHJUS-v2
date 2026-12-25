import csv
from io import BytesIO, StringIO

from openpyxl import load_workbook

from exports import HEADERS, safe_cell
from test_api import login


def test_protected_downloads():
    assert login("paciente").get("/api/exports/csv").status_code == 403
    c = login("gestor")
    response = c.get("/api/exports/csv")
    assert response.status_code == 200
    rows = list(csv.reader(StringIO(response.content.decode("utf-8-sig"))))
    assert rows[0] == list(HEADERS)
    assert len(rows) == 4 and all(
        r[0] == "Vila Aurora" and int(r[3]) >= 5 for r in rows[1:]
    )
    assert rows[0][-2:] == ["UF", "Natureza"]
    assert {tuple(r[-2:]) for r in rows[1:]} == {
        ("PE", "Medicamentos"),
        ("PE", "Exames"),
        ("PE", "Cirurgia"),
    }
    assert sum(int(r[2]) for r in rows[1:]) == 90
    assert c.get("/api/exports/csv?min_age=47").status_code == 404
    assert c.get("/api/exports/csv?outcome=Acordo").status_code == 404
    content = login("gestor2").get("/api/exports/xlsx?demand=Exame").content
    sheet = load_workbook(BytesIO(content)).active
    assert sheet.max_row == 2 and sheet.max_column == len(HEADERS)
    assert sheet["A2"].value == "Vale Azul" and sheet["B2"].value == "Exame"
    assert sheet["H2"].value == "PR" and sheet["I2"].value == "Exames"
    assert safe_cell(" =1+1").startswith("'")


def test_demand_cannot_reveal_complementary_group(monkeypatch):
    from types import SimpleNamespace

    from api import export_view, metrics
    from database import engine
    from filters import Filters

    def export_rows(conn, filters, manager):
        return export_view(conn, filters, manager)[0]

    monkeypatch.setenv("DJ_MODE", "protected")
    manager = SimpleNamespace(
        role="gestor",
        city=1,
        patient=None,
        name="Vila Aurora",
        uf="PE",
        region="Nordeste",
    )
    with engine.connect() as conn:
        # Três pacientes de Exame, dez de Medicamento e dezessete de Cirurgia.
        conn.exec_driver_sql("""
            update claim set demand='Cirurgia',item='Cirurgia B'
            where demand='Exame' and patient between 11 and 30
        """)
        published = export_rows(conn, Filters(), manager)
        assert [(r[1], r[3]) for r in published] == [("Cirurgia", 17)]
        assert export_rows(conn, Filters(demand="Cirurgia"), manager) == published
        for demand in ("Medicamento", "Exame"):
            assert export_rows(conn, Filters(demand=demand), manager) == []
            for low, high in ((0, 119), (20, 119), (20, 39)):
                assert metrics(
                    Filters(demand=demand, min_age=low, max_age=high), manager, conn
                ) == {"protected": True}
        assert (
            export_rows(conn, Filters(demand="Cirurgia", min_age=20), manager) is None
        )
        assert metrics(Filters(min_age=20), manager, conn) == {
            "protected": True,
            "ageRestricted": True,
        }
        for filters in (Filters(), Filters(min_age=20, max_age=39)):
            panel = metrics(filters, manager, conn)
            for key in ("demands", "demandCost", "quartiles"):
                assert set(panel[key]) <= {"Cirurgia"}
            assert set(panel["items"]) == {"Cirurgia B"}
            assert panel["pharmacy"] is None
            assert panel["components"] == panel["courts"] == {}
        assert metrics(Filters(component="CEAF"), manager, conn) == {"protected": True}
        conn.rollback()


def test_equal_population_hides_same_group_for_all_orderings():
    from itertools import permutations

    from distributions import publishable

    groups = [("Cirurgia", 8, 8), ("Exame", 14, 8), ("Medicamento", 4, 3)]
    for order in permutations(groups):
        assert publishable(order) == {"Exame": 14}
