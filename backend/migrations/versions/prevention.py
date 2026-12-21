from alembic import op

revision = "009"
down_revision = "008"


def upgrade():
    op.execute("""alter table projection add column cause text,
    add column avoidable boolean, add column available boolean""")


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
