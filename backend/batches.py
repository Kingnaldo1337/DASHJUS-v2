from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml.common import DefusedXmlException
from fastapi import APIRouter, Body, Depends, HTTPException, Response
from openpyxl.utils.exceptions import InvalidFileException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from imports import import_demo, template

MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def routes(manager, db):
    router = APIRouter(prefix="/api/imports")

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
        try:
            return {"inserted": import_demo(c, content, u.id)}
        except PermissionError as exc:
            raise HTTPException(403) from exc
        except IntegrityError as exc:
            raise HTTPException(409) from exc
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
        ) as exc:
            raise HTTPException(422) from exc

    return router
