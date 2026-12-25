from datetime import date
from io import BytesIO

import pytest
from openpyxl import Workbook
from sqlalchemy.exc import IntegrityError

from database import engine
from imports import FIELDS, import_demo, parse


def sample(*changes):
    book = Workbook()
    sheet = book.active
    sheet.title = "base_processos"
    sheet.append(FIELDS)
    for i, updates in enumerate(changes):
        row = {
            "paciente": "Sintético 1",
            "paciente_id": 1,
            "processo_id": 200 + i,
            "idade": 19,
            "municipio": "Vila Aurora",
            "tipo_demanda": "Exame",
            "item_demandado": "Exame C",
            "desfecho": "Em andamento",
            "data_ajuizamento": date(2025, 1, 1),
            "tempo_tramitacao_dias": 1,
            "custo_estimado": 10,
            "urgente": "Não",
            "liminar": "Não",
            "doenca_rara": "Não",
            "pcd": "Não",
            "sus_exclusivo": "Sim",
            **updates,
        }
        sheet.append([row.get(f) for f in FIELDS])
    data = BytesIO()
    book.save(data)
    return data.getvalue()


@pytest.mark.parametrize(
    "bad",
    [
        {"idade": 120},
        {"custo_estimado": -1},
        {"data_ajuizamento": "x"},
        {"urgente": "x"},
        {"processo_id": 200},
        {"item_demandado": "=1+2"},
    ],
)
def test_invalid(bad):
    with pytest.raises(ValueError):
        parse(sample({}, bad))


def test_import():
    with engine.connect() as c:
        actor = c.exec_driver_sql(
            "select id from account where handle='gestor'"
        ).scalar()
        with pytest.raises(PermissionError):
            import_demo(c, sample({"municipio": "Vale Azul"}), actor)
        assert import_demo(c, sample({}), actor) == 1
        with pytest.raises(IntegrityError):
            import_demo(c, sample({"processo_id": 202}, {"processo_id": 200}), actor)
        assert (
            c.exec_driver_sql("select count(*) from claim where id>=200").scalar() == 1
        )
        c.rollback()
