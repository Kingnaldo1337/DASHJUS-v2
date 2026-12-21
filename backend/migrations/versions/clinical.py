from alembic import op

revision = "012"
down_revision = "011"


def upgrade():
    op.execute("alter table person add column clinical_group text")


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
