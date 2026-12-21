from fastapi.staticfiles import StaticFiles

from api import app

app.mount("/", StaticFiles(directory="public", html=True))
