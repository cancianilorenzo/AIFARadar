# AIFA Drug Shortage API

FastAPI backend that downloads AIFA's current shortage workbook, preserves each shortage lifecycle, and exposes active shortages, history, and analytics. It accepts AIFA's current `.xlsx` format and its current `.ods`/`.csv` publishing variants.

## Run

```bash
python -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation. The default SQLite database is `shortages.db`; override it with `DATABASE_URL`.

Before searching, populate the local database with the current AIFA snapshot:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/system/sync
```

## Endpoints

- `GET /api/v1/shortages/active?search=&page=1&page_size=25`
- `GET /api/v1/shortages/history/{aic}`
- `GET /api/v1/analytics/overview`
- `POST /api/v1/system/sync`

The sync endpoint returns `503` when AIFA cannot be reached and leaves the last known snapshot intact.

## Frontend

The mobile-first React SPA lives in `frontend/` and expects the API at `http://127.0.0.1:8000` by default.

```bash
cd frontend
npm install
npm run dev
```

Copy `.env.example` to `.env` to configure `VITE_API_BASE_URL` for another API deployment.

## Docker

Run the complete production-style stack (frontend, API, and persistent SQLite volume):

```bash
docker compose up --build -d
```

Open `http://localhost:8080`. The `scheduler` service downloads the AIFA
snapshot immediately at startup and every 12 hours thereafter. You can still
force an on-demand refresh with:

```bash
curl -X POST http://localhost:8080/api/v1/system/sync
```

The named Docker volume `aifa_data` retains the database across container restarts. Check status with `docker compose ps` and stop the stack with `docker compose down` (this preserves the data volume).
