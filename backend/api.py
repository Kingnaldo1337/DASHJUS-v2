from hashlib import sha256
from secrets import token_urlsafe
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import text

from access import Credentials, Enrollment, authenticate, locked
from batches import routes as batch_routes
from database import engine
from distributions import chart_series, distributions, protect_cards, publishable
from exports import HEADERS, encode, protected_rows
from filters import Filters
from limits import reserve
from pharmacy import pharmacy_summary
from review_plan import read_plan
from review_plan import routes as plan_routes
from support import routes
from tracking import REFERENCE, guidance, normalize_search, render_summary

app = FastAPI(docs_url=None, redoc_url=None)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
)


@app.middleware("http")
async def security(request: Request, call_next):
    if request.method != "GET" and (
        request.headers.get("x-dashjus") != "1"
        or request.headers.get("sec-fetch-site", "same-origin") != "same-origin"
    ):
        return Response(status_code=403)
    if request.url.path.startswith("/api/") and request.method == "POST":
        if (
            request.headers.get("transfer-encoding")
            or not request.headers.get("content-length", "").isdigit()
        ):
            return Response(status_code=411)
        if int(request.headers["content-length"]) > (
            4000000 if request.url.path == "/api/imports" else 8192
        ):
            return Response(status_code=413)
    response = await call_next(request)
    if response.status_code < 300 and hasattr(request.state, "deadline"):
        response.headers["X-Session-Deadline"] = request.state.deadline.isoformat()
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.path == "/libras.html":
        response.headers["Content-Security-Policy"] = (
            "sandbox allow-scripts; frame-ancestors 'self'; base-uri 'none'"
        )
    elif not request.url.path.startswith("/api/"):
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"
        )
    response.headers.update(
        {
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "SAMEORIGIN"
            if request.url.path == "/libras.html"
            else "DENY",
        }
    )
    return response


def db():
    with engine.begin() as c:
        yield c


def digest(request):
    return sha256(request.cookies.get("dj", "").encode()).hexdigest()


def audit(c, actor, event):
    c.execute(
        text("insert into audit(actor,event) values(:a,:e)"), {"a": actor, "e": event}
    )


def operation_limit(request: Request):
    if locked():
        reserve(request.scope["route"].path, request.method, digest(request))


def user(
    request: Request, _limit=Depends(operation_limit), c=Depends(db, scope="function")
):
    row = (
        c.execute(
            text(
                """select a.id,a.role,a.city,a.patient,a.municipal_admin,a.import_grant,city.name,city.uf,city.region,s.expires,s.idle_until,
                s.idle_until<now()+interval '14 minutes 45 seconds' as renew
                from account a join city on city.id=a.city join session s on s.actor=a.id
                where a.active and s.token=:t and least(s.expires,s.idle_until)>now()
                and s.secure_mode=:mode"""
            ),
            {"t": digest(request), "mode": locked()},
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(401)
    until = row.idle_until
    if row.renew:
        until = c.scalar(
            text("""update session set idle_until=greatest(idle_until,now()+interval '15 minutes')
           where token=:t and least(expires,idle_until)>clock_timestamp() returning idle_until"""),
            {"t": digest(request)},
        )
        if not until:
            raise HTTPException(401)
    request.state.deadline = min(row.expires, until)
    return row


@app.post("/api/demo/{handle}")
def demo(
    handle: Literal["paciente", "gestor", "paciente2", "gestor2"],
    request: Request,
    response: Response,
    c=Depends(db, scope="function"),
):
    if locked():
        raise HTTPException(404)
    return create_session(handle, request, response, c)


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return Response(status_code=422)


@app.get("/api/mode")
def mode():
    return {"locked": locked()}


@app.post("/api/login")
def login(
    data: Credentials,
    request: Request,
    response: Response,
    c=Depends(db, scope="function"),
):
    return check_credentials(data, request, response, c)


@app.post("/api/enroll")
def enroll(
    data: Enrollment,
    request: Request,
    response: Response,
    c=Depends(db, scope="function"),
):
    return check_credentials(data, request, response, c)


def check_credentials(data, request, response, c):
    if not locked():
        raise HTTPException(404)
    status = authenticate(data, request.client.host, c)
    if status == 401:
        c.execute(
            text(
                "insert into audit(actor,event) select id,'Falha de verificação' from account where handle=:h"
            ),
            {"h": data.handle},
        )
    if status != 200:
        return Response(status_code=status)
    return create_session(data.handle, request, response, c)


def create_session(handle, request, response, c):
    actor = c.execute(
        text("select id from account where active and handle=:h"), {"h": handle}
    ).scalar()
    if not actor:
        raise HTTPException(403)
    c.execute(
        text("delete from session where least(expires,idle_until)<=now() or token=:t"),
        {"t": digest(request)},
    )
    token = token_urlsafe(32)
    c.execute(
        text(
            "insert into session(token,actor,expires,secure_mode) values(:t,:a,now()+interval '30 minutes',:mode)"
        ),
        {"t": sha256(token.encode()).hexdigest(), "a": actor, "mode": locked()},
    )
    response.set_cookie(
        "dj", token, httponly=True, samesite="strict", max_age=1800, path="/api"
    )
    audit(c, actor, "Entrada com MFA" if locked() else "Entrada na demonstração")
    return {"ok": True}


@app.post("/api/logout")
def logout(request: Request, response: Response, c=Depends(db, scope="function")):
    c.execute(text("delete from session where token=:t"), {"t": digest(request)})
    response.delete_cookie("dj", path="/api")


# A data de referência vale também para desfechos recebidos por planilha.
CLAIMS = """ from (select id,patient,filed,cost,days,demand,item,urgent,injunction,health,analytics_ready,
    case when greatest(days,7) > cast(:reference as date)-filed
         then 'Em andamento' else outcome end as outcome from claim) k"""
AUTHORIZED = """ join projection pr on pr.claim_id=k.id join person p on p.id=k.patient
    where p.city=:city and (:role='gestor' or k.patient=:patient)"""
scope = CLAIMS + AUTHORIZED


def params(u):
    return {
        "city": u.city,
        "role": u.role,
        "patient": u.patient or -1,
        "reference": REFERENCE,
    }


def public_claim(row):
    info = guidance(row)
    info.pop("events")
    return {
        **dict(row),
        **info,
        "days": info["effective_days"],
        "injunction": info["granted"],
    }


def timeline(row):
    return [
        {"at": at, "track": track, "description": desc}
        for at, track, desc in guidance(row)["events"]
    ]


CLAIM_FIELDS = "select k.id,filed,outcome,health,demand,item,urgent,injunction,days"
CLAIM_ORDER = " order by last_event desc,k.id"


@app.get("/api/home")
def home(request: Request, u=Depends(user), c=Depends(db, scope="function")):
    claims = []
    if u.role == "paciente":
        rows = c.execute(text(CLAIM_FIELDS + scope + CLAIM_ORDER), params(u)).mappings()
        claims = [public_claim(r) for r in rows]
    return {
        "role": u.role,
        "expires": u.expires,
        "deadline": request.state.deadline,
        "city": u.name,
        "claims": claims,
    }


class CaseSearch(BaseModel):
    model_config = {"extra": "forbid", "strict": True}
    query: str = Field(default="", max_length=100, pattern=r"^[^\x00]*$")
    page: int = Field(default=1, ge=1, le=100000)
    ids_only: bool = False
    order: Literal["recent", "number"] = "recent"


@app.post("/api/cases/search")
def search_cases(data: CaseSearch, u=Depends(user), c=Depends(db, scope="function")):
    if u.role != "gestor":
        raise HTTPException(403)
    # Mantém a busca literal sem interpretar curingas ou expor o termo na URL.
    term = normalize_search(data.query)
    match = ""
    if data.query.strip() and not term:
        return {"items": [], "total": 0}
    if term:
        if data.ids_only or term.startswith("#") or term.isdigit():
            match = " and strpos('#'||k.id::text,:query)>0"
        elif term not in normalize_search(f"{u.name} {u.uf or ''}"):
            match = " and strpos(pr.search_terms,:query)>0"
    fields = "select k.id" if data.ids_only else CLAIM_FIELDS
    sql = (
        fields
        + ",count(*) over() as matches"
        + scope
        + match
        + (" order by k.id" if data.order == "number" else CLAIM_ORDER)
        + " limit 10 offset :offset"
    )
    rows = (
        c.execute(
            text(sql),
            {**params(u), "query": term, "offset": (data.page - 1) * 10},
        )
        .mappings()
        .all()
    )
    if data.page > 1 and not rows:
        raise HTTPException(404)
    items = []
    for row in rows:
        fields = dict(row)
        fields.pop("matches")
        items.append(fields if data.ids_only else public_claim(fields))
    return {"total": rows[0]["matches"] if rows else 0, "items": items}


def analytic_scope(filters, u):
    if u.role != "gestor":
        raise HTTPException(403)
    conditions, args = filters.sql()
    where = (
        CLAIMS
        + " left join treatment t on t.claim_id=k.id"
        + AUTHORIZED
        + " and k.analytics_ready"
        + conditions
    )
    args.update(params(u))
    return where, args


def export_view(c, filters, u):
    """Retorna a seleção para arquivo e as demandas municipais publicáveis."""
    where, args = analytic_scope(filters, u)
    if not locked():
        return protected_rows(c, where, args, u.name, u.uf), None

    # Selecionar a categoria só depois da supressão complementar municipal.
    where, args = analytic_scope(Filters(), u)
    rows = protected_rows(c, where, args, u.name, u.uf)
    visible = {row[1] for row in rows}
    if filters != Filters(demand=filters.demand):
        return None, visible
    if filters.demand:
        rows = [row for row in rows if row[1] == filters.demand]
    return rows, visible


@app.get("/api/exports/{kind}")
def export(
    kind: Literal["csv", "xlsx"],
    filters: Annotated[Filters, Query()],
    u=Depends(user),
    c=Depends(db, scope="function"),
):
    rows, _ = export_view(c, filters, u)
    if rows is None:
        raise HTTPException(
            403, "A exportação protegida aceita apenas o filtro de demanda."
        )
    if not rows:
        raise HTTPException(404)
    data, mime = encode(rows, kind)
    audit(c, u.id, "Exportação agregada " + kind)
    return Response(
        data,
        media_type=mime,
        headers={
            "Content-Disposition": f"attachment; filename=dashjus_protegido.{kind}"
        },
    )


def period_allowed(c, filters, u):
    if not filters.full_months():
        return False
    baseline = filters.without_period()
    if baseline == filters:
        return True
    # Reproduzir a supressão da série mensal antes de selecionar o período.
    where, args = analytic_scope(baseline, u)
    months = c.execute(
        text(
            "select to_char(filed,'YYYY-MM'),count(*),count(distinct patient)"
            + where
            + " group by 1"
        ),
        args,
    ).all()
    visible = publishable(months)
    first, last = filters.start.isoformat()[:7], filters.end.isoformat()[:7]
    return all(month in visible for month, _, _ in months if first <= month <= last)


def age_range_allowed(c, filters, u):
    if filters.min_age == 0 and filters.max_age == 119:
        return True
    if filters.min_age % 10 or filters.max_age % 10 != 9:
        return False
    baseline = filters.model_copy(update={"min_age": 0, "max_age": 119})
    where, args = analytic_scope(baseline, u)
    bands = c.execute(
        text(
            "select (age/10*10)::text,count(*),count(distinct patient)"
            + where
            + " group by 1"
        ),
        args,
    ).all()
    # Usar os mesmos rótulos da série de idades, inclusive no desempate.
    visible = publishable(bands)
    outside = 0
    for band, _, people in bands:
        if filters.min_age <= int(band) <= filters.max_age:
            if band not in visible:
                return False
        else:
            outside += people
    # O total municipal menos o recorte também precisa preservar grupos pequenos.
    return outside == 0 or outside >= 5


@app.get("/api/metrics")
def metrics(
    filters: Annotated[Filters, Query()],
    u=Depends(user),
    c=Depends(db, scope="function"),
):
    where, args = analytic_scope(filters, u)
    if locked():
        # O painel inteiro precisa enxergar a mesma atualização municipal.
        c.execute(
            text("select id from city where id=:city for share"), {"city": u.city}
        )
    # Não informar o motivo do bloqueio de um recorte de demanda já oculto.
    rows, visible = export_view(c, filters, u)
    if visible is not None:
        if filters.demand and filters.demand not in visible:
            return {"protected": True}
        if (filters.component or filters.court) and "Medicamento" not in visible:
            return {"protected": True}
    if locked() and not age_range_allowed(c, filters, u):
        return {"protected": True, "ageRestricted": True}
    if locked() and not period_allowed(c, filters, u):
        return {"protected": True, "periodRestricted": True}
    row = (
        c.execute(
            text(
                """select count(*) total,count(distinct patient) pacientes,sum(cost) custo,avg(cost) ticket,avg(effective_days) tempo,
 count(*) filter(where started) started,count(*) filter(where late) late,
 count(*) filter(where continuous) continuous,
 count(*) filter(where avoidable) avoidable,count(*) filter(where available) available,
 count(*) filter(where urgent) urgentes,100.0*avg(granted::int) liminar,
 count(*) filter(where outcome in ('Procedente','Parcialmente procedente','Improcedente')) julgados,
 count(*) filter(where outcome='Procedente') integral,count(*) filter(where outcome='Parcialmente procedente') parcial,
 count(*) filter(where outcome='Em andamento') pendentes,count(*) filter(where outcome='Acordo') acordos"""
                + where
            ),
            args,
        )
        .mappings()
        .one()
    )
    if row.pacientes < 5:
        return {"protected": True}
    data = dict(row)
    data["export"] = {"headers": HEADERS, "rows": rows or []}
    if rows is None:
        data["export"]["restricted"] = True
    data["territory"] = {"name": u.name, "uf": u.uf, "region": u.region}
    # Não publicar variações clínicas entre filtros sobrepostos.
    data["clinical"] = None
    municipal = filters == Filters()
    if municipal:
        groups = c.execute(
            text(
                "select p.clinical_group,count(distinct patient) as people"
                + where
                + " group by 1 order by people desc,1"
            ),
            args,
        ).all()
        if all(label is not None for label, _ in groups):
            safe = publishable([(label, n, n) for label, n in groups])
            data["clinical"] = dict(list(safe.items())[:10])
    # Evitar a diferença entre coortes sobrepostas na consulta protegida.
    profile_allowed = municipal or not locked()
    if not profile_allowed:
        data["profileRestricted"] = True
    data.update(distributions(c, where, args, profile_allowed=profile_allowed))
    show_medicine = visible is None or "Medicamento" in visible
    data["pharmacy"] = pharmacy_summary(c, where, args) if show_medicine else None
    for key, field in [("procedencia", "integral"), ("procedencia_parcial", "parcial")]:
        data[key] = 100 * row[field] / row.julgados if row.julgados else None
    data.update(
        chart_series(
            c, where, args, profile_allowed=profile_allowed, visible_demands=visible
        )
    )
    if visible is not None:
        for key in ("demands", "demandCost", "quartiles"):
            data[key] = {
                label: value for label, value in data[key].items() if label in visible
            }
        if not show_medicine:
            data["components"] = {}
            data["courts"] = {}
    # O escopo já garante um município e o corte de cinco pessoas.
    data["geography"] = {u.name: row.total}
    from prevention import ACTIONS

    # As contagens dos cartões permitem subtrações dentro de cada estrato.
    strata = {}
    for label, n, people, avoidable, available in c.execute(
        text(
            "select cause,count(*),count(distinct patient),avoidable,available"
            + where
            + " group by cause,avoidable,available order by cause"
        ),
        args,
    ):
        strata.setdefault((avoidable, available), []).append((label, n, people))
    data["causes"] = {
        k: v for rows in strata.values() for k, v in publishable(rows).items()
    }
    data["actions"] = {key: ACTIONS[key] for key in data["causes"] if key in ACTIONS}
    protect_cards(c, where, args, data)
    return data


@app.get("/api/pdf/{claim}")
def pdf(claim: int, u=Depends(user), c=Depends(db, scope="function")):
    row = (
        c.execute(
            text("select k.*" + scope + " and k.id=:id"), dict(**params(u), id=claim)
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404)
    audit(c, u.id, "Resumo PDF")
    events = timeline(row)
    return Response(
        render_summary(row, events),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=resumo.pdf"},
    )


class Rating(BaseModel):
    rating: int = Field(ge=1, le=5)


@app.post("/api/feedback")
def feedback(data: Rating, u=Depends(user), c=Depends(db, scope="function")):
    c.execute(
        text("insert into feedback(actor,rating) values(:a,:r)"),
        {"a": u.id, "r": data.rating},
    )
    return {"ok": True}


@app.get("/api/admin")
def admin(u=Depends(user), c=Depends(db, scope="function")):
    if u.role != "gestor":
        raise HTTPException(403)
    return {
        "editable": locked() and u.municipal_admin,
        "canImport": locked() and (u.municipal_admin or u.import_grant),
        "municipality": {"name": u.name, "uf": u.uf, "region": u.region},
        "reviewPlan": read_plan(c, u.city) if locked() else None,
        "accounts": [
            dict(row)
            for row in c.execute(
                text(
                    "select id,handle,role,active,municipal_admin,import_grant,id=:actor as own from account where city=:city order by id"
                ),
                {"actor": u.id, "city": u.city},
            ).mappings()
        ]
        if locked() and u.municipal_admin
        else [],
        "events": [
            dict(r)
            for r in c.execute(
                text(
                    "select event,at,role from audit join account on actor=account.id where city=:city order by at desc limit 20"
                ),
                params(u),
            ).mappings()
        ]
        if not locked() or u.municipal_admin
        else [],
        "rating": c.execute(
            text(
                "select avg(rating) from feedback join account on actor=account.id where city=:city"
            ),
            params(u),
        ).scalar(),
    }


@app.get("/api/history/{claim}")
def history(claim: int, u=Depends(user), c=Depends(db, scope="function")):
    row = (
        c.execute(
            text("select k.*" + scope + " and k.id=:id"), dict(**params(u), id=claim)
        )
        .mappings()
        .first()
    )
    if not row:
        raise HTTPException(404)
    return timeline(row)


class NewAccount(BaseModel):
    model_config = {"extra": "forbid"}
    handle: str = Field(pattern="^[a-z][a-z0-9]{3,31}$")
    role: Literal["gestor", "paciente"]
    patient: int | None = Field(default=None, ge=1, le=60)


def require_admin(u=Depends(user)):
    if not locked() or u.role != "gestor" or not u.municipal_admin:
        raise HTTPException(403)
    return u


@app.post("/api/accounts", status_code=201)
def add_account(
    data: NewAccount, u=Depends(require_admin), c=Depends(db, scope="function")
):
    if (data.role == "paciente") != (data.patient is not None):
        raise HTTPException(422)
    if (
        data.patient
        and not c.execute(
            text("select id from person where id=:p and city=:city"),
            {"p": data.patient, "city": u.city},
        ).first()
    ):
        raise HTTPException(404)
    actor = c.execute(
        text(
            "insert into account(handle,role,patient,city) values(:handle,:role,:patient,:city) on conflict do nothing returning id"
        ),
        {**data.model_dump(), "city": u.city},
    ).scalar()
    if not actor:
        raise HTTPException(409)
    audit(c, u.id, f"Cadastro local #{actor}")
    return {"id": actor}


class State(BaseModel):
    model_config = {"extra": "forbid"}
    active: bool = Field(strict=True)


@app.post("/api/accounts/{actor}")
def update_account(
    actor: int, data: State, u=Depends(require_admin), c=Depends(db, scope="function")
):
    if actor == u.id:
        raise HTTPException(403)
    if not c.execute(
        text(
            "update account set active=:active, import_grant=import_grant and :active where id=:id and city=:city and not municipal_admin returning id"
        ),
        {"active": data.active, "id": actor, "city": u.city},
    ).first():
        raise HTTPException(404)
    if not data.active:
        c.execute(text("delete from session where actor=:a"), {"a": actor})
        c.execute(text("delete from invite where actor=:a"), {"a": actor})
    audit(c, u.id, ("Reativação" if data.active else "Suspensão") + f" #{actor}")
    return {"ok": True}


class ImportPermission(BaseModel):
    model_config = {"extra": "forbid"}
    allowed: bool = Field(strict=True)


@app.post("/api/accounts/{actor}/import")
def delegate_import(
    actor: int,
    data: ImportPermission,
    u=Depends(require_admin),
    c=Depends(db, scope="function"),
):
    if actor == u.id:
        raise HTTPException(403)
    target = c.scalar(
        text("""
      update account set import_grant=:allowed
      where id=:actor and city=:city and active and role='gestor' and not municipal_admin
      returning id
    """),
        {"actor": actor, "city": u.city, "allowed": data.allowed},
    )
    if target is None:
        raise HTTPException(404)
    audit(
        c,
        u.id,
        ("Importação autorizada" if data.allowed else "Importação revogada")
        + f" #{actor}",
    )
    return {"ok": True}


def require_import(u=Depends(user)):
    if not locked() or u.role != "gestor" or not (u.municipal_admin or u.import_grant):
        raise HTTPException(403)
    return u


app.include_router(routes(user, db, audit, scope, params))
app.include_router(batch_routes(require_import, db))
app.include_router(plan_routes(require_admin, db, audit))
