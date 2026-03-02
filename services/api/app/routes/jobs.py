from fastapi import APIRouter
from pydantic import BaseModel, Field
from app.services.queue import enqueue_job

router = APIRouter()

class VinDecodeReq(BaseModel):
    vin: str = Field(min_length=11, max_length=17)

@router.post("/vin-decode")
def vin_decode(req: VinDecodeReq):
    job = enqueue_job("vin_decode", {"vin": req.vin})
    return {"job_id": job.id, "status": "queued"}

@router.post("/seed-demo")
def seed_demo():
    job = enqueue_job("seed_demo", {})
    return {"job_id": job.id, "status": "queued"}

class ImportAcesReq(BaseModel):
    path: str = Field(description="Path inside container, e.g. /import/ACES.xml or /import/aces.zip")

@router.post("/import-aces")
def import_aces(req: ImportAcesReq):
    job = enqueue_job("import_aces", {"path": req.path})
    return {"job_id": job.id, "status": "queued"}

@router.post("/sync-graph")
def sync_graph():
    job = enqueue_job("sync_graph", {})
    return {"job_id": job.id, "status": "queued"}
