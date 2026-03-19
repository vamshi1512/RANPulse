# RANPulse

RANPulse is a production-style telecom portfolio system that emulates Cloud RAN traffic, applies a simulated control plane, and renders the resulting telemetry in a premium network operations console. It is designed to feel like a serious operator-facing product rather than a chart demo.

## Project Overview

RANPulse models multiple seeded nodes across `eu-north`, `eu-central`, `us-east`, and `ap-southeast`. Each simulator tick produces throughput, latency, jitter, packet loss, congestion, active sessions, health, and scale state. The control plane evaluates those signals against policy thresholds, raises incidents, records actions, and streams a live overview to the frontend.

Core capabilities:

- FastAPI backend with RBAC auth, async SQLAlchemy, typed contracts, health endpoints, audit logging, and Prometheus-style metrics
- Redis-backed hot state plus NATS event-bus publishing for live control-plane updates
- React + TypeScript operator console with a cohesive dark NOC visual language, live dashboarding, and protected admin/operator flows
- Replayable deterministic scenarios, seeded historical metrics, realistic incidents, and completed historical run comparisons on first load
- Backend tests, frontend unit tests, Playwright e2e, Docker Compose, GitHub Actions, and local developer shortcuts

## Screenshots

![Dashboard Placeholder](docs/screenshots/dashboard.svg)

![Scenario Placeholder](docs/screenshots/scenarios.svg)

## Architecture Diagram

```mermaid
flowchart LR
  UI["React Operator Console"] --> API["FastAPI API"]
  UI --> WS["WebSocket Live Stream"]
  API --> PG["PostgreSQL"]
  API --> Redis["Redis Hot State"]
  API --> Metrics["/metrics /health /ready"]
  Worker["Simulator + Control Plane Worker"] --> PG
  Worker --> Redis
  Worker --> NATS["NATS Event Bus"]
  API --> NATS
```

## Architecture Notes

Backend domains:

- `auth`: login, current user, RBAC, and admin-only user creation
- `nodes`: registry listing, node detail, recent metrics, actions, and incident summaries
- `metrics`: persisted telemetry, retention, bucketing, and overview aggregation
- `simulation`: traffic generation, historical seed creation, and replay progression
- `policies`: autoscaling thresholds, routing bias, simulator retention, and cadence settings
- `alerts`: incident creation, acknowledgement, notes, and resolution workflows
- `analytics`: dashboard cards, regional summaries, rankings, heatmap data, and scenario banners
- `audit`: administrative and operator change history

Runtime topology:

- `backend`: API, auth, live overview aggregation, metrics endpoint
- `simulator`: deterministic traffic generation plus control-plane policy loop
- `db`: PostgreSQL for metrics history, incidents, actions, scenarios, audit, and users
- `redis`: cached overview snapshots and hot-state fanout support
- `nats`: event-bus transport for simulator and API integration
- `frontend`: Vite-built React console served by nginx

## Simulation Model Explanation

Each node has a deterministic baseline profile:

- node role and domain metadata
- capacity and current scale
- region weight and base load
- vendor and site identity

Scenario phases then apply modifiers over time:

- `load`: traffic intensity multiplier
- `latency_boost`, `jitter_boost`, `packet_loss_boost`: transport degradation
- `congestion_boost`: pushes composite pressure higher
- `health_penalty`: lowers composite node health
- `region_bias`: regional amplification
- `burst_nodes` / `failure_nodes`: targeted node stress and outage behavior

The seeded dataset now includes:

- 16 nodes across production, staging, and lab environments
- region-staggered historical pressure rather than a single flat seed pattern
- realistic acknowledged and open incidents with operator notes
- completed historical replay runs for comparison views on first load

## Demo Credentials

- `admin@ranpulse.dev` / `Admin123!`
- `operator@ranpulse.dev` / `Operator123!`
- `observer@ranpulse.dev` / `Observer123!`

## Local Setup

Prerequisites:

- Docker Desktop or compatible Docker Engine for Compose mode
- Python 3.12+
- Node.js 20+

### Option 1: Docker Compose

```bash
docker compose up --build
```

Endpoints:

- UI: [http://localhost:8080](http://localhost:8080)
- API: [http://localhost:8000](http://localhost:8000)
- OpenAPI: [http://localhost:8000/docs](http://localhost:8000/docs)
- Metrics: [http://localhost:8000/metrics](http://localhost:8000/metrics)
- Readiness: [http://localhost:8000/ready](http://localhost:8000/ready)

### Option 2: Native Development

Backend install:

```bash
cd backend
python3 -m pip install -e '.[dev]'
```

Backend API:

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

Simulator worker:

```bash
cd backend
python3 -m app.worker
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Environment:

- Copy `.env.example` values into your shell or preferred env-file workflow.
- `VITE_WS_BASE_URL` is optional and mainly useful when the frontend points at a non-default API host.

## Developer Experience

Useful shortcuts:

```bash
make backend-install
make frontend-install
make backend-test
make frontend-test
make frontend-e2e
make frontend-build
make verify
make compose-up
make compose-down
```

Container hygiene:

- Backend and frontend build contexts now include `.dockerignore` files
- Compose services include healthchecks and `restart: unless-stopped`
- Frontend nginx exposes `/healthz` for container health probing

## Testing Instructions

Backend:

```bash
cd backend
pytest
```

Frontend quality gate:

```bash
cd frontend
npm run lint
npm run test:run
npm run build
npm run test:e2e
```

Coverage emphasis:

- simulator and policy logic
- alert generation and acknowledgement flows
- API endpoint behavior and validation
- shared UI states and key component rendering
- login, dashboard load, node inspection, policy update, incident acknowledgement, and scenario replay

## CI

GitHub Actions runs:

- backend tests
- frontend lint
- frontend unit tests
- frontend production build
- Playwright e2e

See `.github/workflows/ci.yml` for the full pipeline.

## Future Improvements

- Introduce Alembic migrations and explicit schema versioning
- Add topology graph overlays and geo-linked region visualization
- Replace cache-polled websocket broadcasts with full NATS-backed push fanout
- Add downloadable replay reports and incident postmortem exports
- Introduce policy version history, rollback, and change approvals
