"""Cenários de demonstração, sem indicação clínica ou valor oficial de compra."""

from zlib import crc32

from sqlalchemy import text

from distributions import publishable
from jurisdiction import jurisdiction


def scenario(r):
    def pick(key, n):
        return crc32(f"{r['id']}-{key}".encode()) % n

    incorporated = r["id"] <= 180 and r["id"] % 2 == 0
    component, group = ("CEAF", "1A") if incorporated else ("Não incorporado", "-")
    months = [6, 12, 12, 24][pick("dur", 4)]
    annual = round(float(r["cost"]) * (0.8 + pick("anual", 51) / 100), 2)
    return {
        "id": r["id"],
        "component": component,
        "group": group,
        "months": months,
        "annual": annual,
        "value": round(annual * min(months, 12) / 12, 2),
        "price": round(annual / 12, 2),
        "protocol": incorporated or pick("pcdt", 100) < 28,
        "court": jurisdiction(component, group, annual, r["filed"].year),
    }


def project_medicines(c, rows):
    values = [scenario(r) for r in rows if r["demand"] == "Medicamento"]
    if values:
        c.execute(
            text("""insert into treatment(claim_id,component,group_code,annual,jurisdiction,protocol,duration,claim_value,price)
 values(:id,:component,:group,:annual,:court,:protocol,:months,:value,:price)
 on conflict(claim_id) do update set component=excluded.component,group_code=excluded.group_code,annual=excluded.annual,
 jurisdiction=excluded.jurisdiction,protocol=excluded.protocol,duration=excluded.duration,claim_value=excluded.claim_value,price=excluded.price"""),
            values,
        )


def pharmacy_summary(c, where, args):
    clause = where + " and t.claim_id is not null"
    row = (
        c.execute(
            text(
                """select count(*) as total,count(distinct patient) as people,
 sum(annual) as annual,sum(claim_value) as claim_value,min(price) as low,max(price) as high,
 count(*) filter(where component!='Não incorporado') as included,
 count(distinct patient) filter(where component!='Não incorporado') as positive,
 count(distinct patient) filter(where component='Não incorporado') as negative"""
                + clause
            ),
            args,
        )
        .mappings()
        .one()
    )
    if row.people < 5:
        return None
    rate = (
        None
        if any(0 < n < 5 for n in [row.positive, row.negative])
        else 100 * row.included / row.total
    )
    response = {
        "total": row.total,
        "annual": float(row.annual),
        "claimValue": float(row.claim_value),
        "minPrice": float(row.low),
        "maxPrice": float(row.high),
        "rename": rate,
    }
    for name, expr in [
        (
            "protocol",
            "case when protocol then 'Com protocolo' else 'Sem protocolo' end",
        ),
        ("dispensing", "case when component='CEAF' then 'Estado' else 'A avaliar' end"),
    ]:
        response[name] = publishable(
            c.execute(
                text(
                    f"select {expr},count(*),count(distinct patient)"
                    + clause
                    + " group by 1 order by 1"
                ),
                args,
            ).all()
        )
    return response
