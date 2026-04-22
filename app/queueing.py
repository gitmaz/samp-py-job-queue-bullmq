from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass, field
from typing import Any
from uuid import uuid4


@dataclass
class Job:
    id: str
    type: str
    payload: dict[str, Any]
    priority: int = 0
    attempts: int = 1
    backoff_ms: int = 0
    status: str = "queued"
    created_at: float = field(default_factory=time.time)
    last_error: str | None = None


class InMemoryQueue:
    def __init__(self) -> None:
        self._pq: "queue.PriorityQueue[tuple[int, float, str]]" = queue.PriorityQueue()
        self._jobs: dict[str, Job] = {}
        self._stop = threading.Event()
        self._t = threading.Thread(target=self._worker_loop, daemon=True)
        self._t.start()

    def enqueue(self, *, type: str, payload: dict[str, Any], priority: int, attempts: int, backoff_ms: int) -> Job:
        jid = f"job_{uuid4().hex[:10]}"
        job = Job(id=jid, type=type, payload=payload, priority=priority, attempts=attempts, backoff_ms=backoff_ms)
        self._jobs[jid] = job
        # PriorityQueue: lower sorts first, so negate for "higher = earlier"
        self._pq.put((-priority, job.created_at, jid))
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def snapshot(self) -> dict[str, Any]:
        jobs = list(self._jobs.values())
        return {
            "counts": {
                "queued": sum(1 for j in jobs if j.status == "queued"),
                "active": sum(1 for j in jobs if j.status == "active"),
                "succeeded": sum(1 for j in jobs if j.status == "succeeded"),
                "failed": sum(1 for j in jobs if j.status == "failed"),
            },
            "recent": [
                {"id": j.id, "type": j.type, "status": j.status, "priority": j.priority, "last_error": j.last_error}
                for j in sorted(jobs, key=lambda x: x.created_at, reverse=True)[:20]
            ],
        }

    def _worker_loop(self) -> None:
        while not self._stop.is_set():
            try:
                _, _, jid = self._pq.get(timeout=0.25)
            except queue.Empty:
                continue
            job = self._jobs.get(jid)
            if not job:
                continue
            job.status = "active"
            ok = False
            err: str | None = None
            for attempt in range(1, max(1, job.attempts) + 1):
                try:
                    # Demo job handler: sleep based on payload.
                    time.sleep(float(job.payload.get("sleepSec", 0.05)))
                    ok = True
                    break
                except Exception as e:  # pragma: no cover
                    err = str(e)
                    if job.backoff_ms > 0 and attempt < job.attempts:
                        time.sleep(job.backoff_ms / 1000.0)
            job.last_error = err
            job.status = "succeeded" if ok else "failed"

    def close(self) -> None:
        self._stop.set()
        self._t.join(timeout=1.0)


QUEUE = InMemoryQueue()

