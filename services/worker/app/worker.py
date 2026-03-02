import os
import time
import redis
from rq import Worker, Queue, Connection
from app.config import REDIS_URL

def main():
    conn = redis.from_url(REDIS_URL)
    with Connection(conn):
        w = Worker([Queue("default")])
        w.work(with_scheduler=False)

if __name__ == "__main__":
    main()
