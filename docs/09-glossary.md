# Glossary

This document keeps project terms consistent across docs, code, and future agents.

## Core terms

- `Project`: a local Android codebase being analyzed.
- `Screen`: a logical UI surface, usually an Activity, Fragment, Dialog, Bottom Sheet, or Compose screen.
- `Node`: the graph representation of a screen.
- `Edge`: a navigation or interaction path between two screens.
- `Route`: a computed path from one screen to another.
- `Flow`: a user-chosen or generated sequence of screens/actions to execute.
- `Tag`: a derived label used for filtering and grouping screens.
- `View component`: a child view extracted from layout or UI code.
- `Action`: an interactive behavior such as click, navigate, startActivity, swipe, or back.
- `Run`: an execution of a generated flow, usually through Maestro.
- `Artifact`: a generated file such as YAML, log, screenshot, or export.

## Backend terms

- `Scan`: a project analysis pass that extracts screens, views, and actions.
- `ScreenCandidate`: analyzer output before persistence.
- `ActionCandidate`: analyzer output before persistence.
- `GraphSnapshot`: a saved version of the graph after a scan.
- `AI job`: a request to summarize or explain a screen or route.

## Frontend terms

- `Graph panel`: the SVG-based visualization of screens and edges.
- `Detail panel`: the view that shows one selected screen in depth.
- `Route guidance`: the panel that explains a path between two screens.
- `Flow builder`: the panel that lets a user assemble a custom screen sequence.

## Rules of thumb

- Prefer `screen` when talking about product behavior.
- Prefer `node` when talking about graph rendering.
- Prefer `edge` when talking about connections and navigation.
- Prefer `route` when talking about computed pathfinding.
- Prefer `flow` when talking about a user-selected sequence or Maestro execution.

## Naming guidance

- Use `class_name` for source code names.
- Use `name` for user-facing screen labels.
- Use `module_name` for Gradle or package/module grouping.
- Use `metadata_json` for derived or flexible metadata.
