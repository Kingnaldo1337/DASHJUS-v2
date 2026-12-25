"""Agregações sobre o recorte já autorizado e filtrado."""

from sqlalchemy import text


def publishable(rows):
    """Suprime células pequenas e o menor grupo restante se apenas uma for pequena."""
    visible = [r for r in rows if r[2] >= 5]
    if visible and len(rows) - len(visible) == 1:
        # CSV, gráficos e quartis podem ordenar os mesmos grupos de formas distintas.
        visible.remove(min(visible, key=lambda r: (r[2], r[0])))
    return {key: value for key, value, _ in visible}


def distributions(conn, where, args, *, profile_allowed):
    people = "select patient,age,sum(cost) amount" + where + " group by patient,age"
    bands = conn.execute(
        text(
            """
        with people as ("""
            + people
            + """)
        select case when amount<=1000 then 1 when amount<=10000 then 2
                    when amount<=100000 then 3 else 4 end as band,
               sum(amount),count(*),sum(age)
        from people group by 1 order by 1
        """
        ),
        args,
    ).all()
    count = sum(row[2] for row in bands)
    labels = [
        "Até R$ 1 mil",
        "Mais de R$ 1 mil até R$ 10 mil",
        "Mais de R$ 10 mil até R$ 100 mil",
        "Mais de R$ 100 mil",
    ]
    costs = conn.execute(
        text(
            """
        select demand, percentile_cont(array[0.25,0.5,0.75]) within group (order by cost),
               count(distinct patient),count(*)"""
            + where
            + " group by demand order by demand"
        ),
        args,
    ).all()
    # Trazer somente totais. Campos ausentes não são respostas negativas.
    indicators = {
        "sex": "p.sex='Feminino'",
        "sus_only": "p.sus_only",
        "disability": "p.disability",
        "rare": "p.rare",
        "low_income": "p.low_income",
    }
    columns = [
        f"case when bool_and(({expr}) is not null) then count(distinct patient) filter(where {expr}) end as {key}"
        for key, expr in indicators.items()
    ]
    profile = (
        conn.execute(text("select " + ",".join(columns) + where), args).mappings().one()
        if profile_allowed
        else dict.fromkeys(indicators)
    )
    social = {
        field: n if n is not None and min(n, count - n) >= 5 else None
        for field, n in profile.items()
    }
    return {
        "social": social,
        "idade_media": float(sum(row[3] for row in bands) / count) if count else None,
        "patientCosts": publishable(
            [
                (labels[b - 1], {"people": n, "cost": float(amount)}, n)
                for b, amount, n, _ in bands
            ]
        ),
        "quartiles": publishable(
            [
                (label, {"values": values, "people": n, "cases": cases}, n)
                for label, values, n, cases in costs
            ]
        ),
    }


MERIT = "outcome in ('Procedente','Parcialmente procedente','Improcedente')"
CARD_RULES = {
    **{
        k: (k, "true")
        for k in ("started", "late", "continuous", "avoidable", "available")
    },
    "liminar": ("granted", "true"),
    "urgentes": ("urgent", "true"),
    "pendentes": ("outcome='Em andamento'", "true"),
    "acordos": ("outcome='Acordo'", "true"),
    "julgados": (MERIT, "true"),
    "procedencia": ("outcome='Procedente'", MERIT),
    "procedencia_parcial": ("outcome='Parcialmente procedente'", MERIT),
}


def protect_cards(conn, where, args, data):
    """Ambos os lados de cada indicador devem ser vazios ou ter cinco pessoas."""
    columns = []
    for condition, universe in CARD_RULES.values():
        for prefix in ("", "not "):
            columns.append(
                f"count(distinct patient) filter (where {universe} and {prefix}({condition}))"
            )
    counts = conn.execute(text("select " + ",".join(columns) + where), args).one()
    hidden = []
    for i, key in enumerate(CARD_RULES):
        if any(0 < n < 5 for n in counts[2 * i : 2 * i + 2]):
            data[key] = None
            hidden.append(key)
    data.pop("integral")
    data.pop("parcial")
    data["suppressed"] = hidden


def chart_series(conn, where, args, *, profile_allowed, visible_demands):
    """Aplica o escopo uma vez e mantém a supressão independente por dimensão."""
    # A lista fechada define os únicos identificadores usados no SQL.
    dimensions = {
        "months": "month",
        "results": "outcome",
        "justiceStages": "justice_stage",
        "careStages": "care_stage",
        "courts": "jurisdiction",
        "components": "component",
        "items": "item",
        "demands": "demand",
        "sex": "sex",
        "ages": "decade",
    }
    sums = {"months": "monthlyCost", "demands": "demandCost"}
    # Agregar antes da união evita ordenar dez cópias de cada processo juntas.
    series = []
    for key, column in dimensions.items():
        amount = "sum(cost)" if key in sums else "null::numeric"
        series.append(
            f"select '{key}' as dimension, {column} as label,count(*),"
            f"count(distinct patient),{amount} from cohort "
            f"where {column} is not null group by {column}"
        )
    sql = (
        """
        with cohort as materialized (
            select patient,cost,to_char(filed,'YYYY-MM') as month,
                   outcome,pr.justice_stage,pr.care_stage,t.jurisdiction,t.component,
                   case when cast(:visible_demands as text[]) is null
                          or demand=any(cast(:visible_demands as text[])) then item end as item,
                   demand,case when :profile_allowed then coalesce(p.sex,'Não informado') end as sex,
                   (age/10*10)::text as decade
        """
        + where
        + ") "
        + " union all ".join(series)
        + " order by dimension,label"
    )
    groups = {key: [] for key in (*dimensions, *sums.values())}
    for key, label, cases, people, amount in conn.execute(
        text(sql),
        {
            **args,
            "profile_allowed": profile_allowed,
            "visible_demands": sorted(visible_demands)
            if visible_demands is not None
            else None,
        },
    ):
        value = people if key in ("ages", "sex") else cases
        groups[key].append((label, value, people))
        if key in sums:
            groups[sums[key]].append((label, amount, people))
    return {key: publishable(rows) for key, rows in groups.items()}
