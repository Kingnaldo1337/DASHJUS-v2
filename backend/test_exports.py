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
