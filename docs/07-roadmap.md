# Roadmap

This backlog is ordered by priority for the next implementation steps.

Legend:

- `TODO`: not started yet.
- `DOING`: currently in progress.
- `DONE`: completed.

## DONE

- [x] DONE - Create the docs folder and initial architecture notes.
- [x] DONE - Add graph pan/zoom, filters, search, and Enter-to-jump in the frontend.
- [x] DONE - Persist derived screen tags in backend metadata.
- [x] DONE - Add analyzer tests for the sample Android project.

## DOING

- [ ] DOING - Add arrow-key navigation for graph search results.

## TODO

- [ ] TODO - Stabilize Android source analysis.
- [ ] TODO - Keep scan results deterministic across re-runs.
- [ ] TODO - Preserve screen identity across incremental scans.
- [ ] TODO - Add stronger tests for source parsing, navigation parsing, and graph building.
- [ ] TODO - Keep frontend graph interactions smooth for large projects.
- [ ] TODO - Add a minimap or export to PNG/SVG for large graphs.
- [ ] TODO - Improve route explanation with richer action labels.
- [ ] TODO - Add manual overrides for screen labels, edges, and selectors.
- [ ] TODO - Add richer screen summaries from AI.
- [ ] TODO - Add Compose-specific extraction improvements.
- [ ] TODO - Add better selector ranking for Maestro.
- [ ] TODO - Add graph diff between scans.
- [ ] TODO - Add history view for screenshots and runs.
- [ ] TODO - Add project/module-level analytics.
- [ ] TODO - Support multiple projects in a single workspace more deeply.
- [ ] TODO - Add remote/shared workspace support.
- [ ] TODO - Add Postgres migration path for multi-user setups.
- [ ] TODO - Add device-targeted runs in addition to emulator runs.
- [ ] TODO - Add import/export for graph snapshots and handoff bundles.

## Notes

- When implementing a task, keep analyzer, backend, and frontend contracts aligned.
- Prefer small, testable increments over broad refactors.
- Update [06-handoff.md](./06-handoff.md) whenever the current state changes materially.
