# Quick Start

Run the project in 3 steps:

1. One command

```bash
./start.sh
```

2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
alembic upgrade head
uvicorn app.main:app --reload
```

3. Frontend

```bash
cd frontend
npm install
npm run dev
```

4. Use the app

- Open `http://localhost:5173`
- Create a project with a local Android app path
- Click `Scan active project`
- Inspect the graph, detail panel, route preview, and flow builder

If `./start.sh` is not executable yet, run:

```bash
chmod +x start.sh
```

Useful checks:

- `python3 -m unittest discover -s tests`
- `PYTHONPYCACHEPREFIX=/tmp/python-cache python3 -m compileall -q app scripts tests`

If something fails, see [10-runbook.md](./10-runbook.md).
