"""Preserva o conjunto já publicado e separa as próximas cargas protegidas."""

from alembic import op

revision = "017"
down_revision = "016"


def upgrade():
    op.execute(
        "alter table claim add column analytics_ready boolean not null default true"
    )
    op.execute("create index claim_pending on claim(patient) where not analytics_ready")


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
