from alembic import op

revision = "006"
down_revision = "005"


def upgrade():
    op.execute("""
 CREATE TABLE ticket(id bigserial primary key,actor integer not null references account,category text not null,description varchar(500) not null,claim_id integer references claim,status text not null default 'Recebido',response varchar(500) not null default '',updated timestamptz not null default now());
 CREATE INDEX ticket_actor ON ticket(actor);
 CREATE TABLE usability(id bigserial primary key,score numeric(4,1) not null check(score between 0 and 100));
 """)


def downgrade():
    raise RuntimeError("Restaure cópia isolada")
