# Release Notes

This file records meaningful changes made while working on the project.

## Unreleased

### Added

- Docs folder with overview, architecture, data model, backend, frontend, workflow, handoff, roadmap, questions, glossary, runbook, architecture decisions, testing strategy, and release notes.
- FastAPI backend skeleton with SQLite persistence and analyzer integration.
- React frontend with screen list, detail, route guidance, flow builder, and graph visualization.
- Graph pan/zoom, module/type/tag filters, search, Enter-to-jump, and click-to-detail behavior.
- Derived screen tags stored in backend metadata.
- Analyzer fixtures and tests for sample Android project scanning.

### Changed

- The graph is now more usable for large projects.
- Screen search and filtering are handled in the graph panel.
- The handoff path for new agents is now documented in a single docs folder.

### Notes

- Keep this file updated whenever a significant product or architecture milestone lands.
- If a change affects the work order, also update [07-roadmap.md](./07-roadmap.md) and [08-questions.md](./08-questions.md).
