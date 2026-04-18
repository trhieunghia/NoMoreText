import { useEffect, useMemo, useState } from 'react';
import { api } from './api/client';
import type { Edge, FlowRun, Project, Screen, ViewComponent } from './api/types';
import { FlowBuilderPanel } from './components/FlowBuilderPanel';
import { GraphVisualization } from './components/GraphVisualization';
import { MetricCard } from './components/MetricCard';
import { ProjectPanel } from './components/ProjectPanel';
import { RoutePanel } from './components/RoutePanel';
import { RunPanel } from './components/RunPanel';
import { ScreenDetailPanel } from './components/ScreenDetailPanel';
import { ScreenListPanel } from './components/ScreenListPanel';
import { findPath } from './lib/graph';

type GraphData = {
  project_id: string;
  nodes: Screen[];
  edges: Edge[];
};

const emptyGraph: GraphData = { project_id: '', nodes: [], edges: [] };

export default function App() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [activeProjectId, setActiveProjectId] = useState('');
  const [screens, setScreens] = useState<Screen[]>([]);
  const [edges, setEdges] = useState<Edge[]>([]);
  const [runs, setRuns] = useState<FlowRun[]>([]);
  const [selectedScreenId, setSelectedScreenId] = useState('');
  const [selectedProjectScreen, setSelectedProjectScreen] = useState<Screen | undefined>();
  const [selectedViews, setSelectedViews] = useState<ViewComponent[]>([]);
  const [search, setSearch] = useState('');
  const [fromScreenId, setFromScreenId] = useState('');
  const [toScreenId, setToScreenId] = useState('');
  const [selectedFlowIds, setSelectedFlowIds] = useState<string[]>([]);
  const [graph, setGraph] = useState<GraphData>(emptyGraph);
  const [loading, setLoading] = useState(false);
  const [creatingProject, setCreatingProject] = useState(false);
  const [scanningProject, setScanningProject] = useState(false);
  const [generatingFlow, setGeneratingFlow] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [backendStatus, setBackendStatus] = useState<'unknown' | 'ok' | 'error'>('unknown');

  useEffect(() => {
    void bootstrap();
  }, []);

  useEffect(() => {
    if (projects.length > 0 && !activeProjectId) {
      setActiveProjectId(projects[0].id);
    }
  }, [projects, activeProjectId]);

  useEffect(() => {
    if (!activeProjectId) return;
    void loadProject(activeProjectId);
  }, [activeProjectId]);

  useEffect(() => {
    if (!selectedScreenId) {
      setSelectedProjectScreen(undefined);
      setSelectedViews([]);
      return;
    }

    void loadScreen(selectedScreenId);
  }, [selectedScreenId]);

  async function bootstrap() {
    try {
      const [health, projectList] = await Promise.all([api.health(), api.listProjects()]);
      setBackendStatus(health.status === 'ok' ? 'ok' : 'error');
      setProjects(projectList);
      if (projectList.length > 0) {
        setActiveProjectId(projectList[0].id);
      }
    } catch (err) {
      setBackendStatus('error');
      setError(err instanceof Error ? err.message : 'Failed to connect to backend.');
    }
  }

  async function loadProject(projectId: string) {
    setLoading(true);
    setError(null);
    try {
      const [graphData, screenList, runList] = await Promise.all([
        api.getGraph(projectId).catch(() => emptyGraph),
        api.listScreens(projectId).catch(() => []),
        api.listRuns(projectId).catch(() => []),
      ]);
      setGraph(graphData);
      setScreens(screenList);
      setEdges(graphData.edges);
      setRuns(runList);
      setSelectedFlowIds([]);
      const firstScreen = screenList[0];
      if (firstScreen && !screenList.some((screen) => screen.id === selectedScreenId)) {
        setSelectedScreenId(firstScreen.id);
      }
      if (screenList.length > 0) {
        const firstScreenId = firstScreen.id;
        const secondScreenId = screenList[Math.min(1, screenList.length - 1)].id;
        setFromScreenId((current) => (screenList.some((screen) => screen.id === current) ? current : firstScreenId));
        setToScreenId((current) => (screenList.some((screen) => screen.id === current) ? current : secondScreenId));
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load project data.');
    } finally {
      setLoading(false);
    }
  }

  async function loadScreen(screenId: string) {
    try {
      const [screen, views] = await Promise.all([api.getScreen(screenId), api.listViews(screenId)]);
      setSelectedProjectScreen(screen);
      setSelectedViews(views);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load screen detail.');
    }
  }

  function handleGraphSelect(screenId: string) {
    setSelectedScreenId(screenId);

    const outgoingEdges = edges.filter((edge) => edge.from_screen_id === screenId && edge.to_screen_id);
    const primaryTargetId = outgoingEdges[0]?.to_screen_id ?? '';

    setFromScreenId(screenId);
    setToScreenId(primaryTargetId);
  }

  async function handleCreateProject(payload: { name: string; root_path: string }) {
    setCreatingProject(true);
    setError(null);
    try {
      const project = await api.createProject(payload);
      setProjects((current) => [project, ...current.filter((item) => item.id !== project.id)]);
      setActiveProjectId(project.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to create project.');
    } finally {
      setCreatingProject(false);
    }
  }

  async function handleScanProject(projectId: string) {
    setScanningProject(true);
    setError(null);
    try {
      const response = await api.scanProject(projectId);
      await loadProject(projectId);
      if (response.scan_id) {
        setError(null);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to scan project.');
    } finally {
      setScanningProject(false);
    }
  }

  function toggleFlowScreen(screenId: string) {
    setSelectedFlowIds((current) =>
      current.includes(screenId) ? current.filter((id) => id !== screenId) : [...current, screenId],
    );
  }

  async function handleGenerateFlow() {
    if (!activeProjectId || selectedFlowIds.length < 2) return;
    setGeneratingFlow(true);
    setError(null);
    try {
      await api.createFlowRun({
        project_id: activeProjectId,
        flow_type: 'custom',
        screen_ids: selectedFlowIds,
      });
      await loadProject(activeProjectId);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate flow.');
    } finally {
      setGeneratingFlow(false);
    }
  }

  const metrics = useMemo(
    () => [
      { label: 'Projects', value: projects.length },
      { label: 'Screens', value: screens.length },
      { label: 'Edges', value: edges.length },
      { label: 'Runs', value: runs.length },
    ],
    [projects.length, screens.length, edges.length, runs.length],
  );

  const activeProject = projects.find((project) => project.id === activeProjectId);
  const outgoing = edges.filter((edge) => edge.from_screen_id === selectedScreenId);
  const incoming = edges.filter((edge) => edge.to_screen_id === selectedScreenId);
  const graphNodeCount = graph.nodes.length;
  const routePath = findPath(screens, edges, fromScreenId, toScreenId);
  const routeScreenIds = routePath.map((step) => step.screenId);
  const routeEdgeIds = routePath.map((step) => step.edgeId).filter((value): value is string => Boolean(value));

  return (
    <div className="app-shell">
      <div className="background-blur blur-a" />
      <div className="background-blur blur-b" />

      <ProjectPanel
        projects={projects}
        activeProjectId={activeProjectId}
        onSelectProject={setActiveProjectId}
        onCreateProject={handleCreateProject}
        onScanProject={handleScanProject}
        creating={creatingProject}
        scanning={scanningProject}
      />

      <main className="workspace">
        <section className="hero panel">
          <div className="hero-copy">
            <div className="eyebrow">Local Android project intelligence</div>
            <h2>Map screens, explain routes, and export Maestro flows.</h2>
            <p>
              The dashboard turns Android source into a screen graph you can inspect, route through, and automate.
            </p>
          </div>
          <div className="hero-status">
            <div className={`status-pill status-${backendStatus}`}>{backendStatus === 'ok' ? 'backend connected' : 'backend offline'}</div>
            <div className="status-pill">Active project: {activeProject?.name ?? 'none'}</div>
            <div className="status-pill">Graph nodes: {graphNodeCount}</div>
          </div>
        </section>

        {error && <div className="banner error">{error}</div>}
        {loading && <div className="banner">Loading project data...</div>}

        <section className="metrics-grid">
          {metrics.map((metric) => (
            <MetricCard key={metric.label} label={metric.label} value={metric.value} />
          ))}
        </section>

        <GraphVisualization
          screens={screens}
          edges={edges}
          selectedScreenId={selectedScreenId}
          routeEdgeIds={routeEdgeIds}
          routeScreenIds={routeScreenIds}
          onSelectScreen={handleGraphSelect}
        />

        <section className="main-grid">
          <div className="main-column">
            <ScreenListPanel
              screens={screens}
              selectedScreenId={selectedScreenId}
              query={search}
              onQueryChange={setSearch}
              onSelectScreen={setSelectedScreenId}
            />

            <ScreenDetailPanel
              screen={selectedProjectScreen}
              views={selectedViews}
              outgoing={outgoing}
              incoming={incoming}
            />
          </div>

          <div className="main-column">
            <RoutePanel
              screens={screens}
              edges={edges}
              fromScreenId={fromScreenId}
              toScreenId={toScreenId}
              onFromChange={setFromScreenId}
              onToChange={setToScreenId}
            />

            <FlowBuilderPanel
              screens={screens}
              selectedIds={selectedFlowIds}
              onToggle={toggleFlowScreen}
              onGenerate={handleGenerateFlow}
              generating={generatingFlow}
            />
            <RunPanel runs={runs} />
          </div>
        </section>
      </main>
    </div>
  );
}
