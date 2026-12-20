import os
import subprocess
import sys
import pytest


def test_postgres_ddl(tmp_path):
    env = dict(os.environ, DATABASE_URL="postgresql+psycopg://localhost/test")
    sql = subprocess.check_output(
        [sys.executable, "-m", "alembic", "upgrade", "head", "--sql"],
        env=env,
        text=True,
    )
    assert "SERIAL" in sql and "CREATE TABLE resumes" in sql


def test_postgres_server(tmp_path):
    import socket
    import secrets

    pytest.importorskip("pgserver")
    from pgserver._commands import POSTGRES_BIN_PATH as binaries

    password = secrets.token_hex(24)
    pw = tmp_path / "pw"
    pw.write_text(password)
    data = str(tmp_path / "pg")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    subprocess.run(
        [
            str(binaries / "initdb"),
            "-D",
            data,
            "-U",
            "postgres",
            "-A",
            "scram-sha-256",
            "--pwfile",
            str(pw),
        ],
        check=True,
    )
    ctl = [str(binaries / "pg_ctl"), "-D", data, "-w"]
    subprocess.run(
        ctl
        + ["-l", str(tmp_path / "log"), "-o", f"-h 127.0.0.1 -k '' -p {port}", "start"],
        check=True,
    )
    try:
        url = f"postgresql+psycopg://postgres:{password}@127.0.0.1:{port}/postgres"
        for args in (["upgrade", "head"], ["check"], ["downgrade", "base"]):
            subprocess.run(
                [sys.executable, "-m", "alembic", *args],
                env=dict(os.environ, DATABASE_URL=url),
                check=True,
            )
    finally:
        subprocess.run(ctl + ["stop"], check=True)
