from alembic import op

revision = "004"
down_revision = "003"


def upgrade():
    op.execute("""
 alter table account add column active boolean not null default true;
 alter table person add constraint person_city_key unique(id,city);
 alter table account add constraint account_link foreign key(patient,city) references person(id,city);
 create unique index one_account_per_patient on account(patient) where patient is not null;
 """)


def downgrade():
    raise RuntimeError("Restaure em banco separado")
