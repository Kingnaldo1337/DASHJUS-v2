from database import engine
from seed import seed


def test_idempotent():
    seed()
    with engine.connect() as c:
        assert c.exec_driver_sql("select count(*) from claim").scalar() == 180
