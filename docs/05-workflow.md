# Workflow

## Scan workflow

1. User creates or selects a project.
2. Backend scans the Android source tree.
3. Analyzer extracts screens, views, and actions.
4. Backend stores the graph and scan summary.
5. Frontend refreshes and shows the updated graph.

## Enrichment workflow

1. Backend packs screen context.
2. AI service summarizes the screen.
3. Summary is stored back on the screen record.

## Maestro workflow

1. User selects a route or custom flow.
2. Backend generates Maestro YAML.
3. Emulator runs the flow.
4. Screenshots and logs are collected.
5. Run metadata is persisted.

## UI exploration workflow

1. Search a screen by name or class.
2. Use filters to narrow by module, type, or tag.
3. Click a node to inspect detail.
4. Read the route preview.
5. Build or export a flow.
