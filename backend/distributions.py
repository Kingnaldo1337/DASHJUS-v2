"""Agregações sobre o recorte já autorizado e filtrado."""

from sqlalchemy import text


def publishable(rows):
    """Suprime células pequenas e o menor grupo restante se apenas uma for pequena."""
    visible = [r for r in rows if r[2] >= 5]
    if visible and len(rows) - len(visible) == 1:
        visible.remove(min(visible, key=lambda r: r[2]))
    return {key: value for key, value, _ in visible}


def distributions(conn, where, args):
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
    profile = conn.execute(
        text(
            "select distinct patient,p.sex,p.sus_only,p.disability,p.rare,p.low_income"
            + where
        ),
        args,
    ).all()
    social = {}
    for field in ("sex", "sus_only", "disability", "rare", "low_income"):
        values = [getattr(person, field) for person in profile]
        target = "Feminino" if field == "sex" else True
        n = values.count(target)
        # Não interpretar dados ausentes como resposta negativa.
        social[field] = n if None not in values and min(n, count - n) >= 5 else None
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
