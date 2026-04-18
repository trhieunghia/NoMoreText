# Known Limitations

This file records the current limitations we already know about so future work can focus on the right gaps.

## Analyzer limitations

- XML-based screens are more reliable than Compose screens right now.
- Source parsing still relies heavily on heuristics and regex patterns.
- Dynamic navigation through reflection, wrappers, or custom DSLs may be missed.
- Some screens may be discovered multiple times or partially inferred if the codebase is complex.
- Incremental scan support is not yet fully mature.

## Graph limitations

- Graph layout is heuristic and may become crowded for large projects.
- Search currently jumps to the first matching screen, not a ranked list of matches.
- Pan and zoom are supported, but the graph does not yet have a minimap.
- Route previews are path-based and do not yet explain every intermediate decision in detail.
- Filter chips use derived metadata and may not reflect every real project concept.

## Backend limitations

- SQLite is ideal for local MVP use, but not for shared multi-user production usage.
- Metadata tags are stored in JSON rather than dedicated relational columns.
- The current scan pipeline is oriented around a single local workspace.
- AI summaries are still an enrichment layer, not a source of truth.

## Maestro limitations

- Emulator execution is the default and best-supported path.
- Some selectors may still be brittle if the UI changes often.
- Complex flows may need manual overrides or better selector ranking.
- Per-step screenshots and richer assertions are not fully standardized yet.

## AI limitations

- Local model quality may vary depending on the model and context length.
- API fallback is available, but structured outputs still depend on prompt quality.
- AI summaries can be helpful, but the analyzer and source code remain the primary truth.

## Product limitations

- The project is currently best suited to a single local user.
- Compose support is architectural, but not as complete as XML support.
- There is no minimap, graph diff, or export pipeline yet.
- The docs and roadmap are evolving alongside implementation.

## Practical implication

- Treat current outputs as highly useful but not perfectly complete.
- Prefer confidence scores and manual verification when the graph is used for real navigation work.
- Revisit this file whenever a known limitation is removed or narrowed.
