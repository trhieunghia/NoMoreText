# Overview

NoMoreText is a local-first system that scans an Android project, builds a screen graph, enriches it with AI summaries, runs Maestro flows, captures screenshots, and exposes everything in a web UI.

## Goals

- Scan `Activity`, `Fragment`, and Compose screens from a local Android project.
- Extract views, actions, navigation edges, and source references.
- Generate Maestro YAML to traverse screens and capture screenshots.
- Provide a web UI to inspect screens, routes, and flows.
- Support both local LLMs and API-based LLMs, with local-first behavior.

## Supported scope

- Android Views/XML
- Kotlin and Java
- Jetpack Compose, supported at the architecture level
- Emulator-based execution for Maestro
- Local SQLite metadata storage

## Current product shape

- Backend: FastAPI + SQLAlchemy + SQLite
- Frontend: React + Vite
- Artifact storage: local filesystem
- Graph layout: SVG-based graph with pan, zoom, search, and filters

## Core user stories

- See all screens in a project.
- Click a screen to inspect details.
- Search by name or class and jump to the first match.
- Filter by module, type, and derived tags.
- Visualize a route between screens.
- Build a custom flow and export Maestro YAML.
