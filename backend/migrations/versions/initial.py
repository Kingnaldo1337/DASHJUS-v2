from alembic import op

revision = "001"
down_revision = None


def upgrade():
    op.execute("""
 CREATE TABLE city(id integer primary key, name text unique not null);
 CREATE TABLE person(id integer primary key,city integer references city not null,age int check(age between 0 and 130) not null);
 CREATE TABLE account(id serial primary key, handle text unique not null, city integer references city not null, patient integer references person, role text not null check(role in ('gestor','paciente')),check((role='paciente')=(patient is not null)));
 CREATE TABLE claim(id integer primary key,patient integer references person not null, filed date not null, outcome text not null, cost numeric(14,2) check(cost>=0) not null, days integer check(days>=0) not null, demand text not null,item text not null, urgent boolean not null, injunction boolean not null, health text not null);
 CREATE INDEX claim_patient ON claim(patient);
 CREATE TABLE session(token text primary key,actor int references account not null, expires timestamptz not null);
 CREATE TABLE audit(id bigserial primary key,actor int references account not null,event text not null, at timestamptz default now());
 CREATE TABLE feedback(id bigserial primary key, actor int references account not null, rating int not null check(rating between 1 and 5), at timestamptz default now());
 """)


def downgrade():
    raise RuntimeError("Restaure um snapshot em instância separada")
