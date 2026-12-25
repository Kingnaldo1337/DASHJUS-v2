"""A carga recalcula as projeções dos processos sintéticos após o upgrade."""

from alembic import op

revision = "016"
down_revision = "015"


def upgrade():
    op.execute("alter table projection add column search_terms text")


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
