import type { Edge, FlowRun, Project, Screen, ViewComponent } from './types';

const baseUrl = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${baseUrl}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed: ${response.status}`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return response.json() as Promise<T>;
}

export const api = {
  health: () => request<{ status: string }>('/health'),
  listProjects: () => request<Project[]>('/projects'),
  createProject: (payload: { name: string; root_path: string; package_name?: string | null; app_id?: string | null; notes?: string | null }) =>
    request<Project>('/projects', { method: 'POST', body: JSON.stringify(payload) }),
  listScreens: (projectId?: string) => request<Screen[]>(`/screens${projectId ? `?project_id=${encodeURIComponent(projectId)}` : ''}`),
  getScreen: (screenId: string) => request<Screen>(`/screens/${screenId}`),
  listViews: (screenId: string) => request<ViewComponent[]>(`/screens/${screenId}/views`),
  getGraph: (projectId: string) => request<{ project_id: string; nodes: Screen[]; edges: Edge[] }>(`/graph?project_id=${encodeURIComponent(projectId)}`),
  listEdges: (projectId: string) => request<Edge[]>(`/edges?project_id=${encodeURIComponent(projectId)}`),
  listRuns: (projectId: string) => request<FlowRun[]>(`/runs?project_id=${encodeURIComponent(projectId)}`),
  scanProject: (projectId: string) => request<{ project_id: string; scan_id: string; status: string; file_count: number; screen_count: number; edge_count: number }>(`/projects/${projectId}/scan`, {
    method: 'POST',
  }),
  createFlowRun: (payload: { project_id: string; flow_type: string; screen_ids: string[] }) =>
    request<{ run_id: string; yaml_path?: string | null }>('/flows/generate', {
      method: 'POST',
      body: JSON.stringify({
        project_id: payload.project_id,
        flow_type: payload.flow_type,
        screen_ids: payload.screen_ids,
      }),
    }),
};
