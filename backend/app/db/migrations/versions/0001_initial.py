"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-04-18
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "projects",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("root_path", sa.String(), nullable=False, unique=True),
        sa.Column("package_name", sa.String(), nullable=True),
        sa.Column("app_id", sa.String(), nullable=True),
        sa.Column("last_scan_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
    )
    op.create_index("ix_projects_name", "projects", ["name"])

    op.create_table(
        "project_scans",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("scan_type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("source_hash", sa.String(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("summary_json_path", sa.String(), nullable=True),
    )
    op.create_index("ix_project_scans_project_id", "project_scans", ["project_id"])
    op.create_index("ix_project_scans_status", "project_scans", ["status"])
    op.create_index("ix_project_scans_started_at", "project_scans", ["started_at"])

    op.create_table(
        "source_files",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("file_path", sa.String(), nullable=False),
        sa.Column("file_type", sa.String(), nullable=False),
        sa.Column("hash", sa.String(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=True),
        sa.Column("last_modified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("parsed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("parse_status", sa.String(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("metadata_json", sa.Text(), nullable=True),
        sa.UniqueConstraint("project_id", "file_path", name="uq_source_files_project_path"),
    )
    op.create_index("ix_source_files_project_id", "source_files", ["project_id"])
    op.create_index("ix_source_files_hash", "source_files", ["hash"])
    op.create_index("ix_source_files_parse_status", "source_files", ["parse_status"])

    op.create_table(
        "screens",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("scan_id", sa.String(), sa.ForeignKey("project_scans.id"), nullable=True),
        sa.Column("type", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("class_name", sa.String(), nullable=False),
        sa.Column("module_name", sa.String(), nullable=True),
        sa.Column("file_path", sa.String(), nullable=False),
        sa.Column("layout_path", sa.String(), nullable=True),
        sa.Column("navigation_graph_path", sa.String(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("short_label", sa.String(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("entry_point", sa.Boolean(), nullable=False),
        sa.Column("is_launcher", sa.Boolean(), nullable=False),
        sa.Column("has_screenshot", sa.Boolean(), nullable=False),
        sa.Column("screenshot_status", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("metadata_json", sa.Text(), nullable=True),
        sa.Column("source_ref_json", sa.Text(), nullable=True),
        sa.UniqueConstraint("project_id", "class_name", name="uq_screens_project_class"),
    )
    op.create_index("ix_screens_project_id", "screens", ["project_id"])
    op.create_index("ix_screens_file_path", "screens", ["file_path"])
    op.create_index("ix_screens_class_name", "screens", ["class_name"])
    op.create_index("ix_screens_type", "screens", ["type"])
    op.create_index("ix_screens_confidence", "screens", ["confidence"])

    op.create_table(
        "view_components",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=False),
        sa.Column("view_type", sa.String(), nullable=False),
        sa.Column("resource_id", sa.String(), nullable=True),
        sa.Column("text", sa.Text(), nullable=True),
        sa.Column("hint", sa.Text(), nullable=True),
        sa.Column("content_description", sa.Text(), nullable=True),
        sa.Column("clickable", sa.Boolean(), nullable=False),
        sa.Column("long_clickable", sa.Boolean(), nullable=False),
        sa.Column("swipeable", sa.Boolean(), nullable=False),
        sa.Column("inputable", sa.Boolean(), nullable=False),
        sa.Column("focusable", sa.Boolean(), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False),
        sa.Column("visibility", sa.String(), nullable=True),
        sa.Column("behavior_summary", sa.Text(), nullable=True),
        sa.Column("source_file_path", sa.String(), nullable=True),
        sa.Column("source_line_start", sa.Integer(), nullable=True),
        sa.Column("source_line_end", sa.Integer(), nullable=True),
        sa.Column("selector_priority", sa.Integer(), nullable=False),
        sa.Column("metadata_json", sa.Text(), nullable=True),
    )
    op.create_index("ix_view_components_screen_id", "view_components", ["screen_id"])
    op.create_index("ix_view_components_resource_id", "view_components", ["resource_id"])
    op.create_index("ix_view_components_text", "view_components", ["text"])

    op.create_table(
        "action_edges",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("from_screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=False),
        sa.Column("to_screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=True),
        sa.Column("trigger_type", sa.String(), nullable=False),
        sa.Column("trigger_selector", sa.String(), nullable=True),
        sa.Column("trigger_label", sa.String(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("source_file_path", sa.String(), nullable=True),
        sa.Column("source_line_start", sa.Integer(), nullable=True),
        sa.Column("source_line_end", sa.Integer(), nullable=True),
        sa.Column("metadata_json", sa.Text(), nullable=True),
    )
    op.create_index("ix_action_edges_project_id", "action_edges", ["project_id"])
    op.create_index("ix_action_edges_from_screen_id", "action_edges", ["from_screen_id"])
    op.create_index("ix_action_edges_to_screen_id", "action_edges", ["to_screen_id"])
    op.create_index("ix_action_edges_trigger_type", "action_edges", ["trigger_type"])
    op.create_index("ix_action_edges_confidence", "action_edges", ["confidence"])

    op.create_table(
        "flow_runs",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("flow_type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("entry_screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=True),
        sa.Column("target_screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=True),
        sa.Column("selected_screen_ids_json", sa.Text(), nullable=True),
        sa.Column("yaml_path", sa.String(), nullable=True),
        sa.Column("log_path", sa.String(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("device_name", sa.String(), nullable=True),
        sa.Column("device_type", sa.String(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_flow_runs_project_id", "flow_runs", ["project_id"])
    op.create_index("ix_flow_runs_status", "flow_runs", ["status"])
    op.create_index("ix_flow_runs_flow_type", "flow_runs", ["flow_type"])
    op.create_index("ix_flow_runs_entry_screen_id", "flow_runs", ["entry_screen_id"])
    op.create_index("ix_flow_runs_target_screen_id", "flow_runs", ["target_screen_id"])

    op.create_table(
        "ai_jobs",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=True),
        sa.Column("flow_run_id", sa.String(), sa.ForeignKey("flow_runs.id"), nullable=True),
        sa.Column("job_type", sa.String(), nullable=False),
        sa.Column("provider", sa.String(), nullable=False),
        sa.Column("model_name", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("request_json", sa.Text(), nullable=True),
        sa.Column("response_json", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_ai_jobs_project_id", "ai_jobs", ["project_id"])
    op.create_index("ix_ai_jobs_screen_id", "ai_jobs", ["screen_id"])
    op.create_index("ix_ai_jobs_flow_run_id", "ai_jobs", ["flow_run_id"])
    op.create_index("ix_ai_jobs_job_type", "ai_jobs", ["job_type"])
    op.create_index("ix_ai_jobs_status", "ai_jobs", ["status"])

    op.create_table(
        "run_steps",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("flow_run_id", sa.String(), sa.ForeignKey("flow_runs.id"), nullable=False),
        sa.Column("step_index", sa.Integer(), nullable=False),
        sa.Column("step_type", sa.String(), nullable=False),
        sa.Column("screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=True),
        sa.Column("action_edge_id", sa.String(), sa.ForeignKey("action_edges.id"), nullable=True),
        sa.Column("selector", sa.String(), nullable=True),
        sa.Column("expected_text", sa.Text(), nullable=True),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("screenshot_path", sa.String(), nullable=True),
        sa.Column("log_line_start", sa.Integer(), nullable=True),
        sa.Column("log_line_end", sa.Integer(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("metadata_json", sa.Text(), nullable=True),
    )
    op.create_index("ix_run_steps_flow_run_id", "run_steps", ["flow_run_id"])
    op.create_index("ix_run_steps_step_index", "run_steps", ["step_index"])
    op.create_index("ix_run_steps_screen_id", "run_steps", ["screen_id"])
    op.create_index("ix_run_steps_action_edge_id", "run_steps", ["action_edge_id"])
    op.create_index("ix_run_steps_status", "run_steps", ["status"])

    op.create_table(
        "screenshots",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=False),
        sa.Column("flow_run_id", sa.String(), sa.ForeignKey("flow_runs.id"), nullable=True),
        sa.Column("run_step_id", sa.String(), sa.ForeignKey("run_steps.id"), nullable=True),
        sa.Column("file_path", sa.String(), nullable=False),
        sa.Column("thumb_path", sa.String(), nullable=True),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("metadata_json", sa.Text(), nullable=True),
    )
    op.create_index("ix_screenshots_project_id", "screenshots", ["project_id"])
    op.create_index("ix_screenshots_screen_id", "screenshots", ["screen_id"])
    op.create_index("ix_screenshots_flow_run_id", "screenshots", ["flow_run_id"])
    op.create_index("ix_screenshots_run_step_id", "screenshots", ["run_step_id"])

    op.create_table(
        "graph_snapshots",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("scan_id", sa.String(), sa.ForeignKey("project_scans.id"), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("graph_json_path", sa.String(), nullable=False),
        sa.Column("node_count", sa.Integer(), nullable=False),
        sa.Column("edge_count", sa.Integer(), nullable=False),
        sa.UniqueConstraint("project_id", "version", name="uq_graph_snapshots_project_version"),
    )
    op.create_index("ix_graph_snapshots_project_id", "graph_snapshots", ["project_id"])
    op.create_index("ix_graph_snapshots_scan_id", "graph_snapshots", ["scan_id"])

    op.create_table(
        "manual_overrides",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("target_type", sa.String(), nullable=False),
        sa.Column("target_id", sa.String(), nullable=False),
        sa.Column("field_name", sa.String(), nullable=False),
        sa.Column("old_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("created_by", sa.String(), nullable=True),
    )
    op.create_index("ix_manual_overrides_project_id", "manual_overrides", ["project_id"])
    op.create_index("ix_manual_overrides_target_id", "manual_overrides", ["target_id"])
    op.create_index("ix_manual_overrides_target_type", "manual_overrides", ["target_type"])

    op.create_table(
        "screen_summaries",
        sa.Column("id", sa.String(), primary_key=True, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("screen_id", sa.String(), sa.ForeignKey("screens.id"), nullable=False),
        sa.Column("ai_job_id", sa.String(), sa.ForeignKey("ai_jobs.id"), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("functional_summary", sa.Text(), nullable=True),
        sa.Column("view_summary_json", sa.Text(), nullable=True),
        sa.Column("action_summary_json", sa.Text(), nullable=True),
        sa.Column("route_hint_json", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("provider", sa.String(), nullable=False),
        sa.Column("model_name", sa.String(), nullable=True),
        sa.Column("prompt_version", sa.String(), nullable=True),
    )
    op.create_index("ix_screen_summaries_screen_id", "screen_summaries", ["screen_id"])
    op.create_index("ix_screen_summaries_provider", "screen_summaries", ["provider"])
    op.create_index("ix_screen_summaries_confidence", "screen_summaries", ["confidence"])

    op.create_table(
        "settings",
        sa.Column("key", sa.String(), primary_key=True, nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("scope", sa.String(), nullable=False),
        sa.Column("project_id", sa.String(), sa.ForeignKey("projects.id"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_settings_project_id", "settings", ["project_id"])


def downgrade() -> None:
    op.drop_table("settings")
    op.drop_table("screen_summaries")
    op.drop_table("manual_overrides")
    op.drop_table("graph_snapshots")
    op.drop_table("screenshots")
    op.drop_table("run_steps")
    op.drop_table("flow_runs")
    op.drop_table("ai_jobs")
    op.drop_table("action_edges")
    op.drop_table("view_components")
    op.drop_table("screens")
    op.drop_table("source_files")
    op.drop_table("project_scans")
    op.drop_table("projects")
