import uuid
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Dubbing Job API")

# Fake database: lives in memory, resets on every restart (fixed on Day 11)
jobs = {
    "job_1": {"job_id": "job_1", "video_url": "https://example.com/a.mp4", "target_lang": "fr", "status": "queued"},
    "job_2": {"job_id": "job_2", "video_url": "https://example.com/b.mp4", "target_lang": "hi", "status": "done"},
}


class JobCreate(BaseModel):
    video_url: str
    target_lang: Literal["en", "fr", "es", "hi"]


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/jobs", status_code=201)
async def create_job(job: JobCreate):
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    jobs[job_id] = {
        "job_id": job_id,
        "video_url": job.video_url,
        "target_lang": job.target_lang,
        "status": "queued",
    }
    return jobs[job_id]


@app.get("/jobs")
async def list_jobs(
    status: str | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    
):
    results = list(jobs.values())
    if status is not None:
        results = [job for job in results if job["status"] == status]
    return results[:limit]


@app.get("/jobs/{job_id}")
async def get_job(job_id: str):
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs[job_id]