from hashlib import sha256
from uuid import UUID
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml.common import DefusedXmlException
from fastapi import APIRouter, Body, Depends, HTTPException, Response
from openpyxl.utils.exceptions import InvalidFileException
from pydantic import BaseModel, Field, StrictBool
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from imports import import_demo, template

MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


class Review(BaseModel):
    model_config = {"extra": "forbid", "str_strip_whitespace": True}
    confirmed: StrictBool
    note: str = Field(min_length=10, max_length=2000, pattern=r"^[^\x00]+$")


def routes(manager, db):
    router = APIRouter(prefix="/api/imports")

    @router.get("/history")
    def history(
        before: UUID | None = None, u=Depends(manager), c=Depends(db, scope="function")
    ):
        rows = (
            c.execute(
                text("""
            with visible as not materialized (
                select id,created_at,status,inserted,actor from import_batch
                where city=:city and (:admin or actor=:actor)
            )
            select b.id,b.created_at,b.status,b.inserted,b.actor=:actor as own,
                   r.reviewed_at,case when :admin then r.note end as note
            from visible b
            left join lateral (
                select reviewed_at,note from batch_review
                where batch=b.id order by id desc limit 1
            ) r on true
            where cast(:before as uuid) is null or (b.created_at,b.id) <
                (select created_at,id from visible where id=:before)
            order by b.created_at desc,b.id desc limit 11
        """),
                {
                    "actor": u.id,
                    "city": u.city,
                    "admin": u.municipal_admin,
                    "before": before,
                },
            )
            .mappings()
            .all()
        )
        return {"items": [dict(r) for r in rows[:10]], "more": len(rows) > 10}

    @router.post("/{batch}/reviews", status_code=201)
    def review(
        batch: UUID, data: Review, u=Depends(manager), c=Depends(db, scope="function")
    ):
        if not u.municipal_admin:
            raise HTTPException(403)
        if not data.confirmed:
            raise HTTPException(422)
        saved = c.scalar(
            text("""
            insert into batch_review(batch,reviewer,note)
            select id,:actor,:note from import_batch
            where city=:city and id=:batch and status='accepted'
            returning id
        """),
            {"actor": u.id, "city": u.city, "batch": batch, "note": data.note},
        )
        if saved is None:
            raise HTTPException(404)
        c.execute(
            text("insert into audit(actor,event) values(:actor,:event)"),
            {"actor": u.id, "event": f"Conferência do lote {batch}"},
        )
        return {"ok": True}

    @router.get("/template")
    def sample(u=Depends(manager), c=Depends(db, scope="function")):
        patient = c.execute(
            text("select min(id) from person where city=:city"), {"city": u.city}
        ).scalar_one()
        if not patient:
            raise HTTPException(404)
        return Response(
            template(u.name, patient),
            media_type=MIME,
            headers={"Content-Disposition": "attachment; filename=amostra.xlsx"},
        )

    @router.post("", status_code=201)
    def ingest(
        content: bytes = Body(media_type=MIME),
        u=Depends(manager),
        c=Depends(db, scope="function"),
    ):
        count = 0
        try:
            count = import_demo(c, content, u.id)
            status, code = "accepted", 201
        except PermissionError:
            status, code = "scope", 403
        except IntegrityError as exc:
            if getattr(exc.orig, "sqlstate", None) != "23505":
                raise
            status, code = "duplicate", 409
        except (
            BadZipFile,
            ValueError,
            OverflowError,
            InvalidFileException,
            KeyError,
            StopIteration,
            DefusedXmlException,
            ParseError,
            TypeError,
            OSError,
        ):
            status, code = "invalid", 422
        # O savepoint da carga já desfez qualquer escrita parcial. Uma resposta
        # de erro normal permite confirmar o histórico na transação externa.
        c.execute(
            text("""
            insert into import_batch(city,actor,status,inserted,fingerprint)
            values(:city,:actor,:status,:count,:fingerprint)
        """),
            {
                "city": u.city,
                "actor": u.id,
                "status": status,
                "count": count,
                "fingerprint": sha256(content).digest() if count else None,
            },
        )
        if code != 201:
            return Response(status_code=code)
        return {"inserted": count}

    return router
