from alembic import op

revision = "005"
down_revision = "004"


def upgrade():
    op.execute("""
 create table projection(claim_id integer primary key references claim, effective_days integer not null, granted boolean not null, last_event date not null);
 create index projection_order on projection(last_event desc);
 """)


def downgrade():
    raise RuntimeError("Restaurar cópia isolada")
