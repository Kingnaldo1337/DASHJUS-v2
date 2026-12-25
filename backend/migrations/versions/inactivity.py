from alembic import op

revision = "010"
down_revision = "009"


def upgrade():
    op.execute("""
    alter table session add column idle_until timestamptz;
    update session set idle_until=expires-interval '15 minutes';
    alter table session alter column idle_until set not null;
    alter table session alter column idle_until set default now()+interval '15 minutes'
    """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
