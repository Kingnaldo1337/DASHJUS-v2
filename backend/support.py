from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StringConstraints
from sqlalchemy import text

Message = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
]


class Ticket(BaseModel):
    category: Literal[
        "Erro nos dados", "Problema de acesso", "Sugestão", "Acessibilidade", "Outro"
    ]
    description: Message
    claim_id: int | None = Field(default=None, ge=1, le=999999)


class Reply(BaseModel):
    status: Literal["Recebido", "Em análise", "Resolvido", "Planejado"]
    response: Message


class Survey(BaseModel):
    answers: list[Annotated[int, Field(strict=True, ge=1, le=5)]] = Field(
        min_length=10, max_length=10
    )

    def score(self):
        return 2.5 * sum(5 - x if i % 2 else x - 1 for i, x in enumerate(self.answers))


def routes(user, db, audit, scope, params):
    router = APIRouter(prefix="/api")

    @router.post("/tickets", status_code=201)
    def submit(data: Ticket, u=Depends(user), c=Depends(db, scope="function")):
        if (
            data.claim_id
            and not c.execute(
                text("select k.id" + scope + " and k.id=:id"),
                {**params(u), "id": data.claim_id},
            ).first()
        ):
            raise HTTPException(404)
        ticket = c.execute(
            text(
                "insert into ticket(actor,category,description,claim_id) values(:actor,:category,:description,:claim_id) returning id"
            ),
            {**data.model_dump(), "actor": u.id},
        ).scalar_one()
        audit(c, u.id, f"Relato #{ticket}")
        return {"id": ticket}

    @router.get("/tickets")
    def tickets(u=Depends(user), c=Depends(db, scope="function")):
        rows = c.execute(
            text("""select t.id,t.category,t.description,t.claim_id,t.status,t.response,t.updated from ticket t join account a on a.id=t.actor
  where a.city=:city and (t.actor=:actor or :role='gestor') order by updated desc limit 50"""),
            {**params(u), "actor": u.id},
        ).mappings()
        return [dict(x) for x in rows]

    @router.post("/tickets/{ticket}")
    def reply(
        ticket: int, data: Reply, u=Depends(user), c=Depends(db, scope="function")
    ):
        if u.role != "gestor":
            raise HTTPException(403)
        result = c.execute(
            text("""update ticket set response=:response,status=:status,updated=now()
   where id=:ticket and actor in (select id from account where city=:city) returning id"""),
            {**data.model_dump(), "ticket": ticket, "city": u.city},
        )
        if not result.first():
            raise HTTPException(404)
        audit(c, u.id, f"Resposta #{ticket}")
        return {"ok": True}

    @router.post("/usability")
    def survey(data: Survey, u=Depends(user), c=Depends(db, scope="function")):
        score = data.score()
        c.execute(text("insert into usability(score) values(:score)"), {"score": score})
        return {"score": score}

    return router
