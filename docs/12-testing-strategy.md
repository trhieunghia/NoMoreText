# Testing Strategy

This document explains how we verify the analyzer, backend, frontend, and end-to-end flow.

## Test layers

### 1. Analyzer tests

- Validate manifest parsing.
- Validate source parsing for Kotlin and Java.
- Validate XML layout extraction.
- Validate navigation graph extraction.
- Validate graph building and deduplication.

### 2. Backend tests

- Validate repository CRUD.
- Validate scan service behavior.
- Validate API responses and schema shape.
- Validate metadata persistence.

### 3. Frontend tests

- Validate graph search and filtering behavior.
- Validate route preview selection.
- Validate node selection behavior.
- Validate UI state transitions.

### 4. End-to-end tests

- Scan a sample Android project.
- Render the screen graph.
- Select a node and inspect detail.
- Generate a route.
- Run a Maestro flow.
- Confirm screenshot and log artifacts are created.

## Current verified checks

- `python3 -m unittest discover -s tests`
- `PYTHONPYCACHEPREFIX=/tmp/python-cache python3 -m compileall -q app scripts tests`

## Recommended future additions

- Add frontend component tests for graph search and route selection.
- Add a sample-project integration test for the scan API.
- Add a Maestro dry-run or mocked runner test.
- Add graph snapshot regression tests.

## Test rules

- Keep tests small and deterministic.
- Prefer fixtures over large real-world projects in unit tests.
- Cover bug fixes with regression tests.
- Keep analyzer tests close to the parsing heuristics they validate.
