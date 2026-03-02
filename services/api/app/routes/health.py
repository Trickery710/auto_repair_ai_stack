from fastapi import APIRouter
from app.services.db import db_ping
from app.services.queue import queue_ping

router = APIRouter()

@router.get("/health")
def health():
    return {
        "ok": True,
        "postgres": db_ping(),
        "redis": queue_ping(),
    }
