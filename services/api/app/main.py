from fastapi import FastAPI
from app.routes import health, jobs, query

app = FastAPI(title="Auto Repair AI Stack API", version="0.1.0")

app.include_router(health.router)
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(query.router, prefix="/query", tags=["query"])
