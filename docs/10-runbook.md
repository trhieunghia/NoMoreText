# Runbook

This document is the shortest path to run, test, and inspect the project locally.

## One-command start

```bash
./start.sh
```

## Backend

```bash
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

## Backend tests

```bash
cd backend
python3 -m unittest discover -s tests
```

## Backend syntax check

```bash
cd backend
PYTHONPYCACHEPREFIX=/tmp/python-cache python3 -m compileall -q app scripts tests
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

## Frontend build

```bash
cd frontend
npm run build
```

## Environment notes

- The API defaults to `http://localhost:8000/api`.
- Set `VITE_API_BASE_URL` if the backend is running elsewhere.
- The frontend expects the backend to allow CORS from the Vite dev origin.
- If `./start.sh` is not executable yet, run `chmod +x start.sh`.

## Useful checks

- Scan a project from the UI and verify that screens appear in the graph.
- Click a node and confirm that the detail panel and route preview update.
- Use graph search, filter chips, and Enter-to-jump to move around larger projects.
- Verify that screenshots and Maestro outputs appear in the run artifacts after a flow execution.

## Troubleshooting

- If the frontend build fails, check that Node dependencies are installed.
- If scan results look stale, re-run the project scan from the UI.
- If graph nodes are missing, inspect the analyzer outputs in `backend/app/analyzers/`.
- If Maestro is not available, verify the local emulator and CLI setup first.
