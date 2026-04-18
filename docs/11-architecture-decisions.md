# Architecture Decisions

This file records the choices we have already made so future agents do not reopen them accidentally.

## Chosen defaults

- Backend: Python FastAPI.
- Metadata store: SQLite.
- Execution target: Android emulator.
- AI mode: local-first, API fallback.
- Android support: XML first, Compose supported in the architecture.
- Graph rendering: frontend SVG with pan, zoom, search, and filters.

## Why these choices

- FastAPI fits source parsing, AI orchestration, and metadata APIs well.
- SQLite keeps the system local-first and simple to run on one machine.
- Emulator makes Maestro automation reproducible and easy to reset.
- Local-first AI keeps the app useful even without network access.
- XML-first analysis is more stable than Compose parsing for the first reliable version.
- SVG graph rendering keeps the UI lightweight and direct.

## Stable implementation rules

- Keep analyzer output normalized before persistence.
- Keep heavy artifacts on the filesystem, not in the database.
- Keep graph filters and search client-side for responsiveness.
- Keep route generation deterministic where possible.
- Keep screen identity stable across scans.

## Revisit later if needed

- Postgres for shared or multi-user usage.
- Device-targeted Maestro runs.
- Deeper Compose extraction.
- More advanced AI provider routing.
- Graph export, minimap, and scan diff features.
