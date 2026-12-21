from alembic import op

revision = "013"
down_revision = "012"


def upgrade():
    op.execute("""
    alter table account
      add column municipal_admin boolean not null default false,
      add column import_grant boolean not null default false,
      add constraint scoped_permissions check (
        (not municipal_admin and not import_grant)
        or (role='gestor' and not (municipal_admin and import_grant))
      );
    update account set municipal_admin=true where role='gestor'
      and ((handle='gestor' and city=1) or (handle='gestor2' and city=2));
    """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
