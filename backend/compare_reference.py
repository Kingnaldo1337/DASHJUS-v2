"""Comparação opcional contra checkout de código revisado, sem carregar o Excel."""

import sys
from types import ModuleType
from unittest.mock import patch

import pandas as pd
from petsus.data.demo import enrich_judicialization, enrich_process_tracking
from petsus.data.metrics import calculate_kpis

from database import engine
from test_api import login
from tracking import REFERENCE, guidance


def compare_cases(client, subset, city):
    # Carregar somente o módulo revisado, sem inicializar o painel Streamlit.
    with patch.dict(sys.modules, {"streamlit": ModuleType("streamlit")}):
        from processes import process_list

    name, uf = {1: ("Vila Aurora", "PE"), 2: ("Vale Azul", "PR")}[city]
    data = subset.assign(municipio=name, uf=uf, item_demandado=subset["item"])
    for query in (
        "",
        "SENTENCA",
        " conhecimento ",
        "regulacao",
        "decisao",
        "acordo",
        "exame",
        name,
        uf,
        "inexistente",
    ):
        expected = process_list(data, query)["Processo"].tolist()
        actual = []
        for page in range(1, max(1, (len(expected) + 9) // 10) + 1):
            result = client.post(
                "/api/cases/search",
                json={"query": query, "order": "number", "page": page},
            )
            result.raise_for_status()
            payload = result.json()
            assert payload["total"] == len(expected), (
                city,
                query,
                payload["total"],
                len(expected),
            )
            actual.extend(row["id"] for row in payload["items"])
        assert actual == expected, (city, query)


def compare():
    with engine.connect() as c:
        raw = pd.read_sql(
            "select * from claim where id between 1 and 180 order by id", c
        )
    assert len(raw) == 180
    base = raw.rename(
        columns={
            "id": "processo_id",
            "filed": "data_ajuizamento",
            "days": "tempo_tramitacao_dias",
            "outcome": "desfecho",
            "demand": "tipo_demanda",
            "patient": "paciente_id",
            "cost": "custo_estimado",
        }
    )
    for k, f in [("urgente", "urgent"), ("liminar", "injunction")]:
        base[k] = base[f].map({True: "Sim", False: "Não"})
    base["natureza"] = base.tipo_demanda
    base["idade"] = base.paciente_id + 18
    base["municipio"] = 1 + (base.paciente_id - 1) // 30
    orig = enrich_process_tracking(base, REFERENCE)
    orig["natureza"] = orig.tipo_demanda.replace(
        {"Medicamento": "Medicamentos", "Exame": "Exames"}
    )
    orig = enrich_judicialization(orig)
    for i, r in raw.iterrows():
        x = guidance(r)
        y = orig.iloc[i]
        keys = {
            "deadline": "data_limite_cumprimento",
            "notice": "data_intimacao",
            "decision": "data_decisao",
            "last": "ultima_movimentacao_data",
            "judicial_next": "proxima_acao_judicial",
            "health_next": "proxima_acao_saude",
            "next_stage": "proxima_etapa",
            "phase": "fase_processual",
            "health_stage": "etapa_saude",
            "judicial_stage": "etapa_judicial",
            "effective_days": "tempo_tramitacao_dias",
        }
        for k, f in keys.items():
            v = y[f]
            if pd.isna(v):
                v = None
            elif isinstance(v, pd.Timestamp):
                v = v.date()
            assert x[k] == v, (i, k)
        assert x["late"] == (y.indicador_atraso == "Sim") and x["granted"] == (
            y.liminar == "Sim"
        )
    for city, handle in enumerate(["gestor", "gestor2"], 1):
        with login(handle) as client:
            if "--processes" in sys.argv:
                compare_cases(client, orig[orig.municipio == city], city)
            for demand in ["", "Exame", "Medicamento", "Cirurgia"]:
                subset = orig[orig.municipio == city]
                if demand:
                    subset = subset[subset.tipo_demanda == demand]
                expected = calculate_kpis(subset)
                actual = client.get("/api/metrics", params={"demand": demand}).json()
                # dashboard/views/patients.py conta uma pessoa por recorte.
                people = subset.drop_duplicates("paciente_id").paciente_id
                assert actual["clinical"] == (
                    None if demand else {"Condição A": 12, "Condição B": 9}
                )
                for field, mask in {
                    "sex": people % 2 == 0,
                    "sus_only": people % 5 < 3,
                    "low_income": people % 5 < 2,
                    "rare": people % 7 == 0,
                    "disability": people % 5 == 1,
                }.items():
                    n = int(mask.sum())
                    visible = min(n, len(people) - n) >= 5
                    assert actual["social"][field] == (n if visible else None)
                assert actual["territory"]["uf"] == {1: "PE", 2: "PR"}[city]
                assert actual["geography"] == {actual["territory"]["name"]: len(subset)}
                assert len(expected.keys() & actual.keys()) >= 13
                for label, group in subset.groupby("tipo_demanda"):
                    expected_values = group.custo_estimado.quantile([0.25, 0.5, 0.75])
                    assert (
                        actual["quartiles"][label]["values"] == expected_values.tolist()
                    )
                totals = subset.groupby("paciente_id").custo_estimado.sum()
                bands = pd.cut(totals, [-1, 1000, 10000, 100000, float("inf")])
                groups = [
                    (len(g), g.sum()) for _, g in totals.groupby(bands, observed=True)
                ]
                visible = [x for x in groups if x[0] >= 5]
                if len(groups) - len(visible) == 1 and visible:
                    visible.remove(min(visible, key=lambda x: x[0]))
                assert [
                    (r["people"], r["cost"]) for r in actual["patientCosts"].values()
                ] == visible
                judged = subset[
                    subset.desfecho.isin(
                        ["Procedente", "Parcialmente procedente", "Improcedente"]
                    )
                ]
                checks = {
                    "avoidable": (
                        subset,
                        subset.judicializacao_potencialmente_evitavel == "Sim",
                    ),
                    "available": (
                        subset,
                        subset.disponibilidade_administrativa == "Sim",
                    ),
                    "started": (subset, subset.etapa_saude_ordem > 0),
                    "late": (subset, subset.indicador_atraso == "Sim"),
                    "continuous": (
                        subset,
                        subset.status_andamento == "Tratamento em cumprimento contínuo",
                    ),
                    "liminar": (subset, subset.liminar == "Sim"),
                    "urgentes": (subset, subset.urgente == "Sim"),
                    "acordos": (subset, subset.desfecho == "Acordo"),
                    "pendentes": (subset, subset.desfecho == "Em andamento"),
                    "julgados": (subset, subset.index.isin(judged.index)),
                    "procedencia": (judged, judged.desfecho == "Procedente"),
                    "procedencia_parcial": (
                        judged,
                        judged.desfecho == "Parcialmente procedente",
                    ),
                }
                hidden = {
                    k
                    for k, (base, mask) in checks.items()
                    if any(
                        0 < base.loc[m, "paciente_id"].nunique() < 5
                        for m in (mask, ~mask)
                    )
                }
                assert set(actual["suppressed"]) == hidden
                for field in (
                    "started",
                    "late",
                    "continuous",
                    "avoidable",
                    "available",
                ):
                    expected_count = (
                        None if field in hidden else int(checks[field][1].sum())
                    )
                    assert actual[field] == expected_count, (city, demand, field)
                for column, key in [
                    ("etapa_judicial", "justiceStages"),
                    ("etapa_saude", "careStages"),
                ]:
                    sizes = subset.groupby(column).paciente_id.nunique()
                    safe = sizes[sizes >= 5]
                    if len(sizes) - len(safe) == 1 and not safe.empty:
                        safe = safe.drop(safe.idxmin())
                    assert (
                        actual[key]
                        == subset.groupby(column).size().loc[safe.index].to_dict()
                    ), (city, demand, key)
                published = {}
                for _, part in subset.groupby(
                    [
                        "judicializacao_potencialmente_evitavel",
                        "disponibilidade_administrativa",
                    ]
                ):
                    by_cause = part.groupby("causa_judicializacao")
                    sizes = by_cause.paciente_id.nunique()
                    safe = sizes[sizes >= 5]
                    if len(sizes) - len(safe) == 1 and not safe.empty:
                        safe = safe.drop(safe.idxmin())
                    published.update(by_cause.size().loc[safe.index].to_dict())
                assert actual["causes"] == published
                for k in expected.keys() & actual.keys():
                    if k in hidden:
                        assert actual[k] is None
                        continue
                    assert abs(float(actual[k]) - expected[k]) < 1e-6, (city, demand, k)
            client.post("/api/logout")
    print("180 processos, treze campos e oito recortes comparados.")
    if "--processes" in sys.argv:
        print("20 buscas comparadas com process_list do PETSUS.")


if __name__ == "__main__":
    compare()
