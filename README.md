# samp-py-job-queue-bullmq

Python equivalent of `maz/nodejs/samp-node-job-queue-bullmq`.

## Run

### API
```powershell
cd maz\python\samp-py-job-queue-bullmq
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m app.api
```

### Worker (optional, uses Redis if `REDIS_URL` set)
```powershell
.\.venv\Scripts\python -m app.worker
```

## Env
- `PORT` (default `3000`)
- `REDIS_URL` (optional; if omitted, the API uses an in-memory queue/worker thread)

## Endpoints
- `GET /health`
- `POST /api/v1/jobs`
- `GET /api/v1/jobs/{job_id}`
- `GET /dashboard/queue`
