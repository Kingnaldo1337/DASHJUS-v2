from alembic import op

revision = "015"
down_revision = "014"


def upgrade():
    op.execute("""
    alter table city
      add column review_team text not null default 'Equipe gestora'
        check (review_team in ('Equipe gestora','Vigilância em saúde','Assistência farmacêutica')),
      add column review_days integer not null default 0 check (review_days between 0 and 365),
      add column review_version integer not null default 0 check (review_version >= 0)
    """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
