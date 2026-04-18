# Data Model

## Domain objects

### Project

- Local Android project root.
- Contains screens, scans, runs, screenshots, and graph snapshots.

### Screen

- Represents an `Activity`, `Fragment`, `Dialog`, `BottomSheet`, or Compose screen.
- Key fields: `type`, `name`, `class_name`, `module_name`, `layout_path`, `navigation_graph_path`, `description`, `confidence`, `entry_point`, `is_launcher`, `metadata_json`.

### View component

- Represents important child views on a screen.
- Key fields: `view_type`, `resource_id`, `text`, `hint`, `content_description`, `clickable`, `inputable`, `selector_priority`.

### Action edge

- Represents navigation or interaction from one screen to another.
- Key fields: `from_screen_id`, `to_screen_id`, `trigger_type`, `trigger_selector`, `trigger_label`, `confidence`, `is_verified`.

### Flow run

- Represents a generated or executed flow.
- Key fields: `flow_type`, `status`, `yaml_path`, `log_path`, `screen_ids`, `device_name`.

### Screenshot

- Represents an image artifact produced by Maestro or imported manually.

## Metadata tags

Tags are stored in `Screen.metadata_json` as JSON and are also derived in the frontend as a fallback.

Useful tags:

- `launcher`
- `entry-point`
- `layout-bound`
- `navigation-graph`
- `has-views`
- `xml-layout`
- `compose`

## Persistence rule

- Keep binary artifacts outside the database.
- Keep JSON metadata as text.
- Keep screen identity stable across scans when possible.
