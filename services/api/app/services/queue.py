import redis
from rq import Queue
from app.services.config import REDIS_URL

def _redis():
    return redis.from_url(REDIS_URL)

def queue_ping() -> bool:
    try:
        r = _redis()
        r.ping()
        return True
    except Exception:
        return False

def enqueue_job(task_name: str, payload: dict):
    q = Queue("default", connection=_redis())
    # worker expects a string task_name + payload
    return q.enqueue("app.worker_dispatch.dispatch", task_name=task_name, payload=payload, job_timeout=900)
