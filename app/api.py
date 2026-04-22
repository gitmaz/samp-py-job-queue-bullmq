from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .config import PORT, REDIS_URL
from .queueing import QUEUE


class JobCreateIn(BaseModel):
    type: str = Field(min_length=1)
    priority: int = Field(default=0, ge=0, le=10)
    payload: dict[str, Any] = Field(default_factory=dict)
    attempts: int = Field(default=1, ge=1, le=20)
    backoffMs: int = Field(default=0, ge=0, le=60_000)
    idempotencyKey: str | None = None


app = FastAPI(title="samp-py-job-queue-bullmq")

_idempotency: dict[str, str] = {}


@app.get("/health")
def health():
    return {"ok": True, "redis": bool(REDIS_URL)}


@app.post("/api/v1/jobs")
def submit_job(body: JobCreateIn):
    if body.idempotencyKey and body.idempotencyKey in _idempotency:
        job_id = _idempotency[body.idempotencyKey]
        return {"jobId": job_id, "deduped": True}

    job = QUEUE.enqueue(
        type=body.type,
        payload=body.payload,
        priority=body.priority,
        attempts=body.attempts,
        backoff_ms=body.backoffMs,
    )
    if body.idempotencyKey:
        _idempotency[body.idempotencyKey] = job.id
    return {"jobId": job.id}


@app.get("/api/v1/jobs/{job_id}")
def get_job(job_id: str):
    job = QUEUE.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
        "id": job.id,
        "type": job.type,
        "status": job.status,
        "priority": job.priority,
        "attempts": job.attempts,
        "backoffMs": job.backoff_ms,
        "lastError": job.last_error,
        "createdAt": job.created_at,
    }


@app.get("/dashboard/queue")
def dashboard():
    return QUEUE.snapshot()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.api:app", host="0.0.0.0", port=PORT, reload=False)
