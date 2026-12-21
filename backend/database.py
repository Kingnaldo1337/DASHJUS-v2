import os

from sqlalchemy import URL, create_engine

engine = create_engine(
    URL.create(
        "postgresql+psycopg",
        username="postgres",
        password=os.environ["DJ_PASSWORD"],
        host="127.0.0.1",
        port=55433,
        database="dashjus_test" if os.getenv("DJ_TEST") == "1" else "dashjus_demo",
    ),
    pool_pre_ping=True,
)
