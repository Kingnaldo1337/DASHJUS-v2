"""Backup em memória para a pequena demonstração local."""

import os
import secrets
import subprocess
import sys
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken


def db(*args, data=b""):
    return subprocess.run(
        [
            "docker",
            "compose",
            "-f",
            "compose.yaml",
            "-p",
            "dashjus-demo",
            "exec",
            "-T",
            "db",
            *args,
        ],
        input=data,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


def query(database, sql):
    return db(
        "psql",
        "-XAt",
        "-v",
        "ON_ERROR_STOP=1",
        "-U",
        "postgres",
        "-d",
        database,
        "-c",
        sql,
    )


def inventory(database):
    tables = (
        query(
            database,
            """select quote_ident(tablename) from pg_tables
        where schemaname='public' and tablename not in ('session','invite','throttle')
        order by tablename""",
        )
        .decode()
        .splitlines()
    )
    # Uma única instrução usa a mesma visão dos dados para todas as tabelas.
    parts = [
        f"""select {index} as position, count(*),sha256(convert_to(
        coalesce(string_agg(to_jsonb(t)::text,',' order by to_jsonb(t)::text),''),'UTF8'))
        from public.{table} t"""
        for index, table in enumerate(tables)
    ]
    rows = query(database, " union all ".join(parts) + " order by position")
    return dict(
        zip(tables, (row.split(b"|", 1)[1] for row in rows.splitlines()), strict=True)
    )


def main():
    os.environ["DJ_PASSWORD"] = Path(".env.demo").read_text().strip()
    source = "dashjus_demo"
    key = Path(".env.backup")
    directory = Path(".backups")
    if len(sys.argv) == 1:
        directory.mkdir(exist_ok=True, mode=0o700)
        if not key.exists():
            with key.open("xb") as f:
                f.write(Fernet.generate_key())
        raw = make_dump(source)
        path = directory / (secrets.token_hex(12) + ".fernet")
        with path.open("xb") as f:
            f.write(Fernet(key.read_bytes()).encrypt(raw))
        print(path, flush=True)
    elif len(sys.argv) == 2:
        path = Path(sys.argv[1])
    else:
        raise SystemExit("Uso ./verify-restore [arquivo.fernet]")
    try:
        dump = Fernet(key.read_bytes()).decrypt(path.read_bytes())
    except InvalidToken:
        raise SystemExit("Arquivo inválido ou chave incorreta.")
    verify(source, dump, 180)


def make_dump(source):
    return db(
        "pg_dump",
        "-U",
        "postgres",
        "-Fc",
        "--exclude-table-data=session",
        "--exclude-table-data=invite",
        "--exclude-table-data=throttle",
        source,
    )


def check_history(database):
    actual = query(
        database,
        """
        select (select count(*) from claim where not analytics_ready),
               (select count(*) from import_batch where status='duplicate' and inserted=0),
               (select count(*) from import_batch),
               (select count(*) from batch_review),
               (select count(*) from import_batch b
                  join batch_review r on r.batch=b.id
                  join account a on a.id=r.reviewer and a.city=b.city
                  join city m on m.id=b.city
                 where b.status='accepted' and b.inserted=1 and a.municipal_admin
                   and r.note='Amostra sintética verificada.' and m.review_days=7
                   and m.review_team='Vigilância em saúde'
                   and exists(select 1 from audit where actor=a.id
                              and event='Conferência do lote '||b.id::text))
    """,
    )
    if actual != b"1|4|5|1|1\n":
        raise SystemExit("Histórico, planejamento ou conferência divergente.")
    print(
        "Lote aceito, quatro duplicidades, conferência e auditoria municipal confirmados."
    )


def verify_access():
    if os.getenv("DJ_TEST") != "1" or os.getenv("DJ_MODE") != "protected":
        raise SystemExit("Execute pelo ensaio de acesso protegido.")
    source = "dashjus_test"
    # Marcadores vencidos sem valor de autenticação. A restauração deve excluí-los.
    query(
        source,
        """
        insert into session(token,actor,expires)
          select gen_random_uuid()::text,id,now()-interval '1 day' from account where handle='gestor';
        insert into invite(actor,token,expires)
          select id,gen_random_uuid()::text,now()-interval '1 day' from account where handle='gestor';
    """,
    )
    if (
        query(
            source,
            """select exists(select from session) and exists(select from invite)
                           and exists(select from throttle)""",
        )
        != b"t\n"
    ):
        raise SystemExit("Ensaio sem estado temporário suficiente.")
    cipher = Fernet(Fernet.generate_key())
    encrypted = cipher.encrypt(make_dump(source))
    try:
        cipher.decrypt(encrypted[:-20])
    except InvalidToken:
        pass
    else:
        raise SystemExit("Uma cópia truncada não foi rejeitada.")
    verify(source, cipher.decrypt(encrypted), 181)


def verify(source, dump, count):
    target = "restore_" + secrets.token_hex(6)
    db("createdb", "-U", "postgres", target)
    try:
        db("pg_restore", "-U", "postgres", "--exit-on-error", "-d", target, data=dump)
        if (
            query(
                target,
                "select (select count(*) from session)+(select count(*) from invite)+(select count(*) from throttle)",
            )
            != b"0\n"
        ):
            raise SystemExit("Estado temporário presente na cópia")
        expected = inventory(source)
        actual = inventory(target)
        different = sorted(
            table
            for table in expected.keys() | actual.keys()
            if expected.get(table) != actual.get(table)
        )
        if different:
            raise SystemExit(
                "Tabelas divergentes — "
                + ", ".join(different)
                + ". Verifique escritas concorrentes e a versão da cópia."
            )
        if not actual.get("claim", b"").startswith(f"{count}|".encode()):
            raise SystemExit("Quantidade de processos incompatível com a amostra.")
        if source == "dashjus_test":
            check_history(target)
        print(
            f"{len(actual)} tabelas idênticas, {count} processos. Sessões, convites e limites vazios."
        )
    finally:
        db("dropdb", "-U", "postgres", target)


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1:] == ["--access-test"]:
        verify_access()
    else:
        main()
