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
    return {
        table: query(
            database,
            f"""select count(*),sha256(convert_to(
        coalesce(string_agg(to_jsonb(t)::text,',' order by to_jsonb(t)::text),''),'UTF8'))
        from public.{table} t""",
        )
        for table in tables
    }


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
        raw = db(
            "pg_dump",
            "-U",
            "postgres",
            "-Fc",
            "--exclude-table-data=session",
            "--exclude-table-data=invite",
            "--exclude-table-data=throttle",
            source,
        )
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
        if expected != actual or not actual["claim"].startswith(b"180|"):
            raise SystemExit(
                "A cópia diverge da demonstração atual. Verifique escritas concorrentes."
            )
        print(
            f"{len(actual)} tabelas idênticas, 180 processos. Sessões, convites e limites vazios."
        )
    finally:
        db("dropdb", "-U", "postgres", target)


if __name__ == "__main__":
    os.umask(0o077)
    main()
