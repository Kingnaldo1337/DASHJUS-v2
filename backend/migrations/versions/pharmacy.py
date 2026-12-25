from alembic import op

revision = "008"
down_revision = "007"


def upgrade():
    op.execute("""
 alter table treatment add column protocol boolean,
 add column duration smallint check(duration between 1 and 24),
 add column claim_value numeric(16,2),
 add column price numeric(16,2),
 alter column annual type numeric(16,2)
 """)


def downgrade():
    raise RuntimeError("Restaure em instância isolada")
