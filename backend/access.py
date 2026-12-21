import os
from datetime import datetime, timezone
from hashlib import sha256
from secrets import token_urlsafe

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.fernet import Fernet
from pydantic import BaseModel, Field, SecretStr
from pyotp import TOTP
from sqlalchemy import text

from database import engine

hasher = PasswordHasher()
dummy = hasher.hash(token_urlsafe())


def locked():
    return os.environ.get("DJ_MODE") != "demo"


def cipher():
    return Fernet(os.environ["DJ_KEY"].encode())


class Credentials(BaseModel):
    handle: str = Field(pattern=r"^[a-z0-9]{1,32}$")
    password: SecretStr = Field(min_length=12, max_length=128)
    code: SecretStr = Field(min_length=6, max_length=6)


class Enrollment(Credentials):
    invitation: SecretStr = Field(min_length=32, max_length=100)
    secret: SecretStr = Field(min_length=32, max_length=32)


def issue(handle):
    token = token_urlsafe(32)
    with engine.begin() as c:
        actor = c.execute(
            text("select id from account where handle=:h for update"), {"h": handle}
        ).scalar_one()
        c.execute(
            text("""insert into invite values(:a,:token,now()+interval '15 minutes')
  on conflict(actor) do update set token=excluded.token,expires=excluded.expires"""),
            {"a": actor, "token": sha256(token.encode()).hexdigest()},
        )
        c.execute(
            text("insert into audit(actor,event) values(:a,'Convite local emitido')"),
            {"a": actor},
        )
    return token


def authenticate(data, ip):
    with engine.begin() as c:
        c.execute(text("delete from throttle where expires<=now()"))
        for bucket, limit in [("ip:" + ip, 30), ("account:" + data.handle, 5)]:
            count = c.execute(
                text("""insert into throttle values(:b,1,now()+interval '5 minutes')
    on conflict(bucket) do update set attempts=throttle.attempts+1 returning attempts"""),
                {"b": bucket},
            ).scalar_one()
            if count > limit:
                return 429
        row = (
            c.execute(
                text(
                    "select id,password_hash,otp,last_step from account where handle=:h for update"
                ),
                {"h": data.handle},
            )
            .mappings()
            .first()
        )
        if isinstance(data, Enrollment):
            if (
                not row
                or not c.execute(
                    text(
                        "select actor from invite where actor=:a and token=:t and expires>now()"
                    ),
                    {
                        "a": row.id,
                        "t": sha256(
                            data.invitation.get_secret_value().encode()
                        ).hexdigest(),
                    },
                ).first()
            ):
                return 401
            secret = data.secret.get_secret_value()
            if any(x not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567" for x in secret):
                return 401
        else:
            try:
                hasher.verify(
                    row.password_hash if row and row.password_hash else dummy,
                    data.password.get_secret_value(),
                )
            except VerifyMismatchError:
                if row:
                    c.execute(
                        text(
                            "insert into audit(actor,event) values(:a,'Acesso negado')"
                        ),
                        {"a": row.id},
                    )
                return 401
            if not row or not row.otp:
                return 401
            secret = cipher().decrypt(bytes(row.otp)).decode()
        now = datetime.now(timezone.utc)
        step = int(now.timestamp()) // 30
        if not TOTP(secret).verify(data.code.get_secret_value(), for_time=now):
            return 401
        if isinstance(data, Enrollment):
            c.execute(
                text("update account set password_hash=:p,otp=:s where id=:a"),
                {
                    "p": hasher.hash(data.password.get_secret_value()),
                    "s": cipher().encrypt(secret.encode()),
                    "a": row.id,
                },
            )
            c.execute(text("delete from invite where actor=:a"), {"a": row.id})
            c.execute(text("delete from session where actor=:a"), {"a": row.id})
        elif step <= (row.last_step or 0):
            return 401
        c.execute(
            text("update account set last_step=:s where id=:a"),
            {"s": step, "a": row.id},
        )
        return 200


if __name__ == "__main__":
    import sys
    from pathlib import Path

    with Path(sys.argv[2]).open("x") as out:
        out.write(issue(sys.argv[1]))
