# Open Questions

This file tracks architecture decisions that are still open or may change later.

## Data and persistence

- Do we keep using SQLite for single-user local mode, or add a Postgres profile for shared workspaces?
- Do we persist derived tags as a real column, or keep them inside `metadata_json` only?
- Do we need a separate history table for scan snapshots, or is the current graph snapshot table enough?

## Analyzer scope

- How far do we want Compose support to go in the first production-quality version?
- Do we need incremental scanning with file hashing before improving AI or UI features?
- Do we want stronger AST parsing for Kotlin and Java, or is regex plus heuristics enough for the near term?

## Navigation and flow

- Should route finding prefer shortest path, highest-confidence path, or a hybrid score?
- Do we want manual overrides to be first-class UI objects, or just backend patch records?
- Should search jump to the first visible match only, or include hidden nodes that match filters?

## Maestro execution

- Is emulator-only good enough for the long term, or should device runs be added in the core workflow?
- Do we need per-step screenshots, or only key screen screenshots?
- Do we want a richer selector strategy before optimizing flow generation?

## AI strategy

- Should local models stay the default forever, or only until the project reaches a certain quality bar?
- Do we want one provider abstraction for text-only output, or a more structured tool-calling contract later?
- Should AI summaries be cached aggressively, or regenerated whenever code changes?

## Product shape

- Is this tool meant to stay single-user and local-first, or become a shared internal service later?
- Do we want project-level analytics in the main UI, or keep the product focused on screen intelligence only?
- Which matters more next: better analysis depth, better graph UX, or better automation coverage?

## Default assumptions for now

- Local-first is the default.
- SQLite is acceptable for MVP and solo usage.
- Emulator is the default execution target.
- XML-first analysis is the priority, with Compose support growing alongside it.
