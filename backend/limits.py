"""Janelas por conta no modo protegido. Não armazenar token ou URL no contador."""

from fastapi import HTTPException
from sqlalchemy import text

from database import engine

# Parâmetros locais, sujeitos a revisão institucional.
LIMITS = {
    "/api/imports": ("import", 5),
    "/api/imports/template": ("template", 15),
    "/api/exports/{kind}": ("export", 20),
    "/api/pdf/{claim}": ("pdf", 30),
    "/api/metrics": ("metrics", 120),
    "/api/cases/search": ("cases", 180),
    "/api/accounts/{actor}/import": ("accounts", 30),
    "/api/accounts": ("accounts", 30),
    "/api/accounts/{actor}": ("accounts", 30),
}
RESERVE = text("""
insert into throttle(bucket, attempts, expires)
select :prefix || a.id::text, 1, now() + interval '5 minutes'
from session s join account a on a.id=s.actor
where a.active and s.secure_mode and s.token=:token
  and least(s.expires,s.idle_until)>now()
on conflict(bucket) do update set
  attempts=case when throttle.expires<=now() then 1
                else least(throttle.attempts+1,:cap) end,
  expires=case when throttle.expires<=now() then excluded.expires
               else throttle.expires end
returning attempts, greatest(1,ceil(extract(epoch from expires-now())))::int as wait
""")


def reserve(path, method, token):
    group, limit = LIMITS.get(
        path, ("write", 30) if method == "POST" else ("read", 300)
    )
    # Encerra antes da operação. Uma rejeição do lote não devolve a tentativa.
    with engine.begin() as conn:
        result = conn.execute(
            RESERVE,
            {
                "prefix": f"op:{group}:",
                "token": token,
                "cap": limit + 1,
            },
        ).first()
    if result is None:
        raise HTTPException(401)
    if result.attempts > limit:
        raise HTTPException(
            429,
            "Limite de operações atingido.",
            headers={"Retry-After": str(result.wait)},
        )
