export type Project = {
  id: string;
  name: string;
  root_path: string;
  package_name?: string | null;
  app_id?: string | null;
  status: string;
  notes?: string | null;
};

export type Screen = {
  id: string;
  project_id: string;
  scan_id?: string | null;
  type: string;
  name: string;
  class_name: string;
  module_name?: string | null;
  file_path: string;
  layout_path?: string | null;
  navigation_graph_path?: string | null;
  description?: string | null;
  short_label?: string | null;
  confidence: number;
  entry_point: boolean;
  is_launcher: boolean;
  has_screenshot: boolean;
  screenshot_status: string;
  status: string;
  metadata_json?: string | null;
};

export type ViewComponent = {
  id: string;
  screen_id: string;
  view_type: string;
  resource_id?: string | null;
  text?: string | null;
  hint?: string | null;
  content_description?: string | null;
  clickable: boolean;
  long_clickable: boolean;
  swipeable: boolean;
  inputable: boolean;
  focusable: boolean;
  enabled: boolean;
  visibility?: string | null;
  behavior_summary?: string | null;
  source_file_path?: string | null;
  source_line_start?: number | null;
  source_line_end?: number | null;
  selector_priority: number;
};

export type Edge = {
  id: string;
  project_id: string;
  from_screen_id: string;
  to_screen_id?: string | null;
  trigger_type: string;
  trigger_selector?: string | null;
  trigger_label?: string | null;
  description?: string | null;
  confidence: number;
  is_verified: boolean;
  source_file_path?: string | null;
  source_line_start?: number | null;
  source_line_end?: number | null;
};

export type FlowRun = {
  id: string;
  project_id: string;
  flow_type: string;
  status: string;
  name?: string | null;
  yaml_path?: string | null;
  log_path?: string | null;
  error_message?: string | null;
};
