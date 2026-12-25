"""Planejamento local de conferência. Nenhuma carga é agendada."""

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from tracking import REFERENCE


class ReviewPlan(BaseModel):
    model_config = {"extra": "forbid", "strict": True}
    team: Literal["Equipe gestora", "Vigilância em saúde", "Assistência farmacêutica"]
    days: int = Field(ge=0, le=365)
    version: int = Field(ge=0, le=2147483646)


def read_plan(c, city):
    row = (
        c.execute(
            text("""
        select review_team as team, review_days as days, review_version as version,
               last_batch as imported_at,
               (last_batch at time zone 'America/Fortaleza')::date
                   + nullif(review_days,0) as due
        from city m left join lateral (
            select created_at as last_batch from import_batch
            where city=m.id and status='accepted'
            order by created_at desc, id desc limit 1
        ) latest on true where m.id=:city
    """),
            {"city": city},
        )
        .mappings()
        .one()
    )
    return {**row, "reference": REFERENCE}


def routes(admin, db, audit):
    router = APIRouter()

    @router.post("/api/municipality/review")
    def edit(data: ReviewPlan, u=Depends(admin), c=Depends(db, scope="function")):
        saved = c.scalar(
            text("""
            update city set review_team=:team,review_days=:days,
                            review_version=review_version+1
            where id=:city and review_version=:version returning id
        """),
            {**data.model_dump(), "city": u.city},
        )
        if saved is None:
            raise HTTPException(409, "O planejamento foi alterado em outra sessão.")
        audit(
            c, u.id, f"Plano de conferência atualizado · {data.team} · {data.days} dias"
        )
        return read_plan(c, u.city)

    return router
