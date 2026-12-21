from alembic import op

revision = "002"
down_revision = "001"


def upgrade():
    op.execute("""
 ALTER TABLE account ADD COLUMN password_hash text, ADD COLUMN otp bytea, ADD COLUMN last_step bigint;
 ALTER TABLE session ADD COLUMN secure_mode boolean not null default false;
 CREATE TABLE invite(actor int primary key references account, token text unique not null, expires timestamptz not null);
 CREATE TABLE throttle(bucket text primary key, attempts int not null, expires timestamptz not null);
 """)


def downgrade():
    raise RuntimeError("Restaure uma cópia isolada")
