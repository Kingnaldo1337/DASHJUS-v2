"""Projeção das duas trilhas recalculada na carga sintética."""

from alembic import op

revision = "007"
down_revision = "006"


def upgrade():
    op.execute("""
 alter table projection add column justice_stage text,
 add column care_stage text, add column started boolean,
 add column late boolean, add column continuous boolean
 """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
