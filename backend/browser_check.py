"""Entrada de teste com build estático e banco descartável."""

import os

from fastapi.staticfiles import StaticFiles

from api import app

if os.getenv("DJ_TEST") != "1" or os.getenv("DJ_MODE") != "protected":
    raise RuntimeError("Exige ambiente de teste protegido")
app.mount("/", StaticFiles(directory="../web/dist", html=True))
