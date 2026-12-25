from alembic import op

revision = "003"
down_revision = "002"


def upgrade():
    op.execute("""
 CREATE TABLE treatment(claim_id int primary key references claim, component text not null, group_code text not null, annual numeric(14,2) not null check(annual>=0), jurisdiction text not null);
 CREATE TABLE movement(id bigserial primary key,claim_id int references claim not null,at date not null,track text not null,description text not null,unique(claim_id,track,at,description));
 CREATE INDEX movement_claim ON movement(claim_id,at);
 """)


def downgrade():
    raise RuntimeError("Use um banco novo para restauração")
