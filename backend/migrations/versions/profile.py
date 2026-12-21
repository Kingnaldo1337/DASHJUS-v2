from alembic import op

revision = "011"
down_revision = "010"


def upgrade():
    op.execute("""
    alter table city add column uf varchar(2), add column region text;
    alter table person add column sex text, add column sus_only boolean,
        add column disability boolean, add column rare boolean,
        add column low_income boolean
    """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
