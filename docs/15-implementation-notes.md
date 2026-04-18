# Implementation Notes

This file captures short, practical notes for future code changes.

## General rules

- Keep changes small and testable.
- Prefer extending existing abstractions over adding parallel ones.
- Do not mix parsing, persistence, and UI logic in one layer.
- Keep analyzer output normalized before it reaches the database.
- Keep Markdown docs concise and link to the canonical files.

## Analyzer notes

- Treat `ProjectScanner` as the entrypoint for source analysis.
- Keep XML and Compose extraction separate.
- Preserve source references and confidence scores whenever possible.
- Normalize navigation identifiers before matching them to screen names.
- Use JSON metadata for flexible or derived fields.

## Backend notes

- Keep repositories thin and deterministic.
- Store large artifacts on disk instead of in SQLite.
- Update migrations whenever a real schema field changes.
- Re-run analyzer tests after changing parsing heuristics.
- Keep API response schemas aligned with ORM models.

## Frontend notes

- Keep graph search and filters client-side for responsiveness.
- Keep graph interactions connected to the selected screen state.
- Avoid making the graph panel depend on backend-only details.
- Prefer derived view state over duplicated source-of-truth state.

## Docs notes

- Update `docs/README.md` when adding a new doc file.
- Keep `06-handoff.md` current when the implementation state changes materially.
- Record unresolved architecture choices in `08-questions.md`.
- Record completed decisions in `11-architecture-decisions.md`.
