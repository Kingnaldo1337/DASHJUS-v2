"""Exportações limitadas a estatísticas publicáveis da área do gestor."""

import csv
from io import BytesIO, StringIO

from openpyxl import Workbook
from sqlalchemy import text

from distributions import publishable

HEADERS = (
    "Município",
    "Tipo de demanda",
    "Processos",
    "Pacientes",
    "Custo total (R$)",
    "Custo médio (R$)",
    "Tempo médio (dias)",
)


def protected_rows(conn, where, args, city):
    rows = conn.execute(
        text(
            """select demand,count(*),count(distinct patient),sum(cost),avg(cost),avg(effective_days)"""
            + where
            + " group by demand order by demand"
        ),
        args,
    ).all()
    return list(
        publishable(
            [
                (
                    d,
                    [
                        city,
                        d,
                        n,
                        people,
                        round(total, 2),
                        round(mean, 2),
                        round(days, 2),
                    ],
                    people,
                )
                for d, n, people, total, mean, days in rows
            ]
        ).values()
    )


def safe_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def encode(rows, kind):
    safe = [[safe_cell(v) for v in r] for r in rows]
    if kind == "csv":
        file = StringIO()
        writer = csv.writer(file)
        writer.writerow(HEADERS)
        writer.writerows(safe)
        return file.getvalue().encode("utf-8-sig"), "text/csv"
    book = Workbook()
    sheet = book.active
    sheet.title = "Base protegida"
    sheet.append(HEADERS)
    for r in safe:
        sheet.append(r)
    sheet.freeze_panes = "A2"
    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 24
    out = BytesIO()
    book.save(out)
    return (
        out.getvalue(),
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
