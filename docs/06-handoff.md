# Handoff Notes

This file is the shortest path for a new agent to resume work.

## What already exists

- Backend FastAPI app and SQLite persistence.
- Analyzer for manifest, source, XML layout, navigation, and heuristics.
- Unit tests for the analyzer.
- Frontend dashboard with graph, filters, route guidance, and flow builder.
- Derived tags stored in `Screen.metadata_json` and exposed to the frontend.

## Good starting files

- [`backend/app/services/scan_service.py`](../backend/app/services/scan_service.py)
- [`backend/app/analyzers/project_scanner.py`](../backend/app/analyzers/project_scanner.py)
- [`backend/app/analyzers/source_parser.py`](../backend/app/analyzers/source_parser.py)
- [`backend/app/analyzers/navigation_parser.py`](../backend/app/analyzers/navigation_parser.py)
- [`frontend/src/components/GraphVisualization.tsx`](../frontend/src/components/GraphVisualization.tsx)
- [`frontend/src/lib/graph.ts`](../frontend/src/lib/graph.ts)
- [`frontend/src/App.tsx`](../frontend/src/App.tsx)

## Current behavior summary

- Clicking a graph node selects the screen, updates the detail panel, and previews a route.
- Search filters by screen name or class.
- Enter in search jumps to the first matching screen and focuses it.
- Pan/zoom are available in the graph panel.

## Verified status

- Backend tests pass with `python3 -m unittest discover -s tests`.
- Backend syntax passes with `PYTHONPYCACHEPREFIX=/tmp/python-cache python3 -m compileall -q app scripts tests`.

## Next good tasks

- Improve search navigation with arrow-key cycling.
- Add minimap or export as PNG/SVG for large graphs.
- Add richer AI summaries and route explanations.
- Persist manual overrides for screen labels and edge targets.
