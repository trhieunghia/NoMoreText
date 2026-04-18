# Frontend

## Stack

- React
- Vite
- TypeScript
- Plain SVG-based graph rendering

## Main screens

- Project panel
- Screen list
- Screen detail
- Route guidance
- Flow builder
- Run logs
- Graph visualization

## Graph behavior

- Pan with drag.
- Zoom with mouse wheel.
- Fit to screen with one click.
- Filter by module, screen type, tag, and search query.
- Click a node to open detail and route preview.
- Press Enter in search to jump to the first matching screen.

## Frontend data flow

- Load projects and the active project graph.
- Render screens and edges.
- Compute route paths in the client for quick preview.
- Keep the graph and detail panels linked through a shared selected screen state.

## Current UI status

- Graph visualization is live.
- Search, filters, and selection focus are implemented.
- Route preview updates when a node is selected.
