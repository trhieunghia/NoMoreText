# Backend

## Stack

- FastAPI
- SQLAlchemy
- SQLite
- Alembic migrations
- Python-based analyzer pipeline

## Main folders

- `backend/app/main.py`: FastAPI entrypoint
- `backend/app/api/`: route handlers
- `backend/app/services/`: business logic
- `backend/app/analyzers/`: source scanning and graph building
- `backend/app/db/`: ORM models and migrations
- `backend/app/repositories/`: persistence helpers
- `backend/tests/`: analyzer tests and fixtures

## Analyzer pipeline

1. Index project files.
2. Parse `AndroidManifest.xml`.
3. Parse Kotlin and Java source.
4. Parse XML layouts.
5. Parse navigation graphs.
6. Normalize screens, views, and actions.
7. Attach derived metadata and tags.
8. Persist the graph into the database.

## Important implementation details

- `ProjectScanner` is the analyzer entrypoint.
- `SourceParser` extracts screens and actions from source files.
- `XmlLayoutParser` extracts child views from XML.
- `NavigationParser` extracts destinations and navigation actions.
- `ScanService` clears stale graph data and writes the new scan result.

## API surface

- `POST /projects/{project_id}/scan`
- `GET /projects`
- `GET /screens`
- `GET /screens/{screen_id}`
- `GET /screens/{screen_id}/views`
- `GET /graph?project_id=...`
- `POST /flows/generate`
- `GET /runs?project_id=...`

## Current backend status

- Analyzer tests are passing.
- SQLite schema and Alembic migrations exist.
- Screen metadata includes derived tags in JSON form.
