from alembic import op

revision = "014"
down_revision = "013"


def upgrade():
    op.execute("""
    create table import_batch (
        id uuid primary key default gen_random_uuid(),
        city integer not null references city,
        actor integer not null references account,
        created_at timestamptz not null default clock_timestamp(),
        status text not null check(status in ('accepted','duplicate','invalid','scope')),
        inserted integer not null check(inserted between 0 and 10000),
        fingerprint bytea,
        check ((status='accepted') = (inserted>0)),
        check ((status='accepted') = (fingerprint is not null)),
        check (octet_length(fingerprint)=32)
    );
    create index municipal_batches on import_batch(city,created_at desc,id desc);
    create index operator_batches on import_batch(actor,created_at desc,id desc);
    create table batch_review (
        id bigserial primary key,
        batch uuid not null references import_batch,
        reviewer integer not null references account,
        reviewed_at timestamptz not null default clock_timestamp(),
        note text not null check(char_length(trim(note)) between 10 and 2000)
    );
    create index latest_review on batch_review(batch,id desc);
    """)


def downgrade():
    raise RuntimeError("Restaure em banco isolado")
