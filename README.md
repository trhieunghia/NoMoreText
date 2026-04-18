# NoMoreText

Project docs live in [`docs/`](./docs/README.md).

Backend:

```bash
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL` if the API is not running at `http://localhost:8000/api`.

Tests:

```bash
cd backend
python -m unittest discover -s tests
```
