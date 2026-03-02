# Auto Repair AI Stack (Dockerized) — Reference Implementation

This repo is a **deployable Docker stack** for building an automotive repair intelligence database:
- **Relational backbone** in Postgres (+ pgvector for embeddings)
- **Graph relationships** in Neo4j (optional but recommended)
- **Queue + workers** via Redis + RQ
- **API** via FastAPI
- **Ingestion jobs**: VIN decode, NHTSA recalls/complaints scaffolding, ACES/PIES parsing scaffolding, pluggable scrapers

> Note: This is a production-grade **design + runnable baseline**. Some data sources require paid licenses
> (e.g., ACES/PIES datasets) or have Terms that restrict scraping. This stack includes adapter hooks
> so you can ingest data **you have the rights to use**.

---

## Quick start

### 1) Requirements
- Docker + Docker Compose v2

### 2) Configure environment
Copy `.env.example` to `.env` and adjust if desired.

### 3) Start the stack
```bash
docker compose up -d --build
```

### 4) Open services
- API: http://localhost:8080/docs
- Neo4j Browser: http://localhost:7474  (user/pass in `.env`)
- MinIO Console: http://localhost:9001 (optional object storage for raw files)

### 5) Run a smoke test
```bash
curl -s http://localhost:8080/health | jq
curl -s -X POST http://localhost:8080/jobs/vin-decode -H 'Content-Type: application/json' \
  -d '{"vin":"1GNEK13Z64R298984"}' | jq
curl -s http://localhost:8080/jobs/seed-demo | jq
```

---

## What’s inside

### Services (docker-compose)
- `postgres`  : Postgres 16 + pgvector, initialized with `/db/init.sql`
- `neo4j`     : graph DB for assembly/component/DTC relationships
- `redis`     : job queue
- `minio`     : S3-compatible storage (optional, for raw XML/HTML/attachments)
- `api`       : FastAPI app (enqueue jobs, query DB)
- `worker`    : RQ workers (ingestion + parsing tasks)

### Data model
See:
- `db/init.sql` (relational schema)
- `docs/schema.md` (explanation + mapping)
- `docs/architecture.mmd` (Mermaid diagram)

### Roadmap / implementation plan
See `docs/roadmap.md`.

---

## Common workflows

### Import licensed ACES fitment data
1. Place ACES XML (or zipped XML) into a local folder.
2. Mount it into the worker (see compose volume example in `docker-compose.yml`).
3. Use endpoint:
```bash
curl -s -X POST http://localhost:8080/jobs/import-aces \
  -H 'Content-Type: application/json' -d '{"path":"/import/ACES.xml"}' | jq
```

### Add a new ingestion source
- Create an adapter in `services/worker/app/adapters/`
- Register it in `services/worker/app/tasks.py`
- Add a job endpoint in `services/api/app/routes/jobs.py`

---

## Safety & legality
This stack is built to ingest:
- public data (e.g., NHTSA endpoints)
- datasets you are licensed to use (ACES/PIES, TecDoc, OEM EPC exports, etc.)
- your own shop/fleet data (work orders, verified fixes, parts usage)

Do **not** scrape sources that prohibit it. Prefer API or licensed feeds.

---

## License
MIT (for the code in this repo).
# auto_repair_ai_stack
