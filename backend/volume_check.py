"""Ensaio ASGI e PostgreSQL em banco efêmero criado por ./dev volume."""

import os
from concurrent.futures import ThreadPoolExecutor
from statistics import median, quantiles
from time import perf_counter

from fastapi.testclient import TestClient
from sqlalchemy import event, text

from api import app
from database import engine


def expand():
    if os.getenv("DJ_TEST") != "1" or os.getenv("DJ_MODE") != "demo":
        raise SystemExit("Use ./dev volume")
    with engine.begin() as c:
        if c.scalar(text("select current_database()")) != "dashjus_test":
            raise SystemExit("Banco de teste obrigatório")
        if c.scalar(text("select count(*) from claim")) != 180:
            raise SystemExit("A amostra inicial diverge dos 180 processos")
        # Clonar também as projeções para medir leitura, sem contar o enriquecimento.
        c.execute(
            text("""
        insert into person(id,city,age,sex,sus_only,disability,rare,low_income,clinical_group)
        select id+60*n,city,age,sex,sus_only,disability,rare,low_income,clinical_group
        from person cross join generate_series(1,99) n;
        insert into claim(id,patient,filed,outcome,cost,days,demand,item,urgent,injunction,health)
        select id+180*n,patient+60*n,filed,outcome,cost,days,demand,item,urgent,injunction,health
        from claim cross join generate_series(1,99) n;
        insert into projection(claim_id,effective_days,granted,last_event,justice_stage,care_stage,
                               started,late,continuous,cause,avoidable,available,search_terms)
        select claim_id+180*n,effective_days,granted,last_event,justice_stage,care_stage,
               started,late,continuous,cause,avoidable,available,search_terms
        from projection cross join generate_series(1,99) n;
        insert into treatment(claim_id,component,group_code,annual,jurisdiction,protocol,duration,claim_value,price)
        select claim_id+180*n,component,group_code,annual,jurisdiction,protocol,duration,claim_value,price
        from treatment cross join generate_series(1,99) n;
        analyze person; analyze claim; analyze projection; analyze treatment
        """)
        )


def request(client, action):
    start = perf_counter()
    if action == "busca":
        response = client.post(
            "/api/cases/search", json={"query": "Exame", "page": 100}
        )
    else:
        response = client.get(
            "/api/metrics", params={"demand": "Exame"} if action == "filtro" else {}
        )
    response.raise_for_status()
    data = response.json()
    elapsed = 1000 * (perf_counter() - start)
    if action == "busca":
        assert data["total"] == 3000 and len(data["items"]) == 10
        assert all(
            (item["id"] - 1) % 60 < 30 and item["item"] == "Exame C"
            for item in data["items"]
        )
    else:
        count = 9000 if action == "painel" else 3000
        assert data["total"] == count and data["pacientes"] == count // 3
        assert sum(data["demandCost"].values()) == data["custo"]
        assert data["geography"] == {"Vila Aurora": count}
    return elapsed


def profile(client):
    costs = []

    def before(conn, cursor, sql, params, context, many):
        context.started = perf_counter()

    def after(conn, cursor, sql, params, context, many):
        costs.append(
            (1000 * (perf_counter() - context.started), " ".join(sql.split())[:48])
        )

    event.listen(engine, "before_cursor_execute", before)
    event.listen(engine, "after_cursor_execute", after)
    try:
        request(client, "painel")
    finally:
        event.remove(engine, "before_cursor_execute", before)
        event.remove(engine, "after_cursor_execute", after)
    for elapsed, label in sorted(costs, reverse=True)[:5]:
        print(f"{elapsed:.1f} ms SQL · {label}")


def main():
    expand()
    with TestClient(app, headers={"X-Dashjus": "1"}) as client:
        client.post("/api/demo/gestor").raise_for_status()
        print("18.000 processos sintéticos, 6.000 pessoas, dois municípios")
        for action in ("painel", "filtro", "busca"):
            request(client, action)
        profile(client)
        with ThreadPoolExecutor(max_workers=4) as pool:
            for action in ("painel", "filtro", "busca"):
                times = list(pool.map(request, [client] * 20, [action] * 20))
                p95 = quantiles(times, n=100, method="inclusive")[94]
                print(
                    f"{action}: 20 consultas, 4 trabalhadores, p50 {median(times):.0f} ms, p95 {p95:.0f} ms"
                )
        client.post("/api/logout").raise_for_status()


if __name__ == "__main__":
    main()
