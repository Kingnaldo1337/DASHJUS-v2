import os

from sqlalchemy import URL, create_engine

container = os.getenv("DJ_CONTAINER") == "1"
engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=os.environ["DJ_PASSWORD"],
        host="db" if container else "127.0.0.1",
        port=5432
        if container
        else (55434 if os.getenv("DJ_PROTECTED") == "1" else 55433),
        database="dashjus_test" if os.getenv("DJ_TEST") == "1" else "dashjus_demo",
    ),
    pool_pre_ping=True,
    hide_parameters=True,
)
