# TriageFlow

Production-grade AI Incident Root Cause Analyzer for SRE and platform teams.

## Current Implementation (Scaffold v0.1)

- FastAPI backend scaffold with health endpoint and webhook ingestion endpoint (`/ingest/alert`)
- Unified alert normalization pipeline for alertmanager-style payloads
- Redis-backed deduplication using incident fingerprint (`service + alert_name + labels hash`) with 5-minute suppression window
- Hexagonal adapter base contract (`MonitoringAdapter`) and initial Datadog adapter implementation
- SQLAlchemy domain models for incidents, signals, reports, runbooks, postmortems, integrations
- Initial Alembic migration created (incidents table)

## Architecture decisions (v1)

- **SSE over WebSocket**: one-way server->client streaming for analysis updates is simpler and aligns with append-only analysis feed semantics.
- **pgvector over managed vector DB**: keeps operational complexity low and colocates transactional + semantic data in PostgreSQL.
- **Redis Streams over Kafka (v1)**: lower operational overhead for early stage while preserving event-driven evolution path.

## Local backend run

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn app.main:app --reload
```

## Environment variables

- `POSTGRES_DSN`
- `REDIS_URL`
- `DEDUP_WINDOW_SECONDS`
- `DATADOG_API_BASE`
- `DATADOG_APP_BASE`
- `DATADOG_TIMEOUT_SECONDS`

## Adding a new monitoring adapter

1. Create `backend/app/adapters/<platform>.py`
2. Implement `MonitoringAdapter` abstract methods:
   - `health_check()`
   - `fetch_metrics()`
   - `fetch_logs()`
   - `fetch_monitors()`
3. Register adapter in factory/registry (next iteration).

## Claude reasoning loop tuning

- Iteration cap target: `max_iterations=8`
- Timeout budget target for reasoning loop: `<=35s`
- Future location for settings: `backend/app/agent/core.py` + settings.
