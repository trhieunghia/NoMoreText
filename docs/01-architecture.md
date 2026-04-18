# Architecture

## High-level layout

```mermaid
flowchart LR
  WEB[Frontend UI] --> API[FastAPI API]
  API --> ANA[Analyzer]
  API --> AI[AI Service]
  API --> MZ[Maestro Service]
  API --> DB[(SQLite)]
  API --> FS[(Filesystem artifacts)]
```

## Responsibilities

- Frontend UI: display screens, details, routes, flows, logs, and graph visualization.
- FastAPI API: expose project, screen, graph, flow, and run endpoints.
- Analyzer: scan Android source code and build the graph.
- AI Service: enrich the graph with summaries and route explanations.
- Maestro Service: generate YAML, run flows, and collect screenshots.
- SQLite: store metadata only.
- Filesystem: store screenshots, logs, YAML, and cached scan outputs.

## Design principles

- Keep source parsing separate from graph building.
- Keep AI output separate from static analysis output.
- Store heavy artifacts on disk, not in the database.
- Make the schema easy to migrate from SQLite to Postgres later.
- Keep frontend filters and graph interactions local and responsive.

## Current implementation style

- Analyzer output is normalized into `ScreenCandidate`, `ViewCandidate`, and `ActionCandidate`.
- Backend persists those into ORM models.
- Frontend consumes the backend graph and renders it directly.
