from __future__ import annotations
import psycopg
from psycopg.rows import dict_row
from app.config import POSTGRES_HOST, POSTGRES_PORT, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD

def conn():
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
        row_factory=dict_row,
    )

def execute(sql: str, params: dict | None = None) -> None:
    with conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
        c.commit()

def fetchone(sql: str, params: dict | None = None) -> dict | None:
    with conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchone()

def fetchall(sql: str, params: dict | None = None) -> list[dict]:
    with conn() as c:
        with c.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchall()
