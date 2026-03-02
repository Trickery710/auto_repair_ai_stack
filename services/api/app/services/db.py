from __future__ import annotations
import psycopg
from psycopg.rows import dict_row
from app.services.config import POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

def _conn():
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        row_factory=dict_row,
    )

def db_ping() -> bool:
    try:
        with _conn() as c:
            with c.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return True
    except Exception:
        return False

def execute(sql: str, params: dict | None = None) -> None:
    with _conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
        c.commit()

def fetchone(sql: str, params: dict | None = None) -> dict | None:
    with _conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchone()

def fetchall(sql: str, params: dict | None = None) -> list[dict]:
    with _conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchall()
