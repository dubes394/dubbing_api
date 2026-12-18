import uuid
from typing import Annotated, Literal
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Dubbing Job API")

# Fake database: lives in memory, resets on every restart (fixed on Day 11)
jobs = {}

Language = Literal['en', 'fr', 'es', 'hi']
SUPPORTED_VIDEO_TYPES = ('.mp4', '.mov', '.mkv')

class JobCreate(BaseModel):
    video_url: HttpUrl
    source_lang: Language
    target_lang: Language
    duration_seconds: Annotated[float, Field(..., gt=0, lt=3600, description ="Video length in seconds, max 1 hour ")]
    priority: Annotated[int, Field(ge=1, le=5)] = 3
    @field_validator("video_url")
    @classmethod
    def must_be_video_file(cls, value):
        if not str(value).lower().endswith(SUPPORTED_VIDEO_TYPES):
            raise ValueError(f"video must be one of {SUPPORTED_VIDEO_TYPES}")
        return value

    @model_validator(mode="after")
    def languages_must_differ(self):
        if self.source_lang == self.target_lang:
            raise ValueError("source_lang and target_lang must be different")
        return self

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

@app.post("/jobs", status_code=201)
async def create_job(job: JobCreate):
    job_id = f"job_{uuid.uuid4().hex[:8]}"
    jobs[job_id] = {
        "job_id": job_id,
        **job.model_dump(mode="json"),
        "status": "queued",
    }
    return jobs[job_id]