import { useMemo, useRef, useState, type KeyboardEvent, type PointerEvent, type WheelEvent } from 'react';

import type { Edge, Screen } from '../api/types';
import { collectGraphFacets, deriveScreenTags, buildGraphLayout } from '../lib/graph';

type GraphVisualizationProps = {
  screens: Screen[];
  edges: Edge[];
  selectedScreenId: string;
  routeEdgeIds: string[];
  routeScreenIds: string[];
  onSelectScreen: (screenId: string) => void;
};

type PanState = {
  pointerId: number;
  startX: number;
  startY: number;
  translateX: number;
  translateY: number;
  moved: boolean;
};

const MIN_SCALE = 0.35;
const MAX_SCALE = 2.75;

function toggleValue(values: string[], value: string) {
  return values.includes(value) ? values.filter((item) => item !== value) : [...values, value];
}

function normalizeLabel(value: string) {
  return value.replaceAll('-', ' ');
}

export function GraphVisualization({
  screens,
  edges,
  selectedScreenId,
  routeEdgeIds,
  routeScreenIds,
  onSelectScreen,
}: GraphVisualizationProps) {
  const [selectedModules, setSelectedModules] = useState<string[]>([]);
  const [selectedTypes, setSelectedTypes] = useState<string[]>([]);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState('');
  const [hideNonMatches, setHideNonMatches] = useState(false);
  const [scale, setScale] = useState(1);
  const [translate, setTranslate] = useState({ x: 0, y: 0 });
  const panRef = useRef<PanState | null>(null);

  const facets = useMemo(() => collectGraphFacets(screens), [screens]);
  const normalizedSearchQuery = searchQuery.trim().toLowerCase();
  const tagByScreenId = useMemo(() => {
    const map = new Map<string, string[]>();
    for (const screen of screens) {
      map.set(screen.id, deriveScreenTags(screen));
    }
    return map;
  }, [screens]);

  const matchesByScreenId = useMemo(() => {
    const moduleSet = new Set(selectedModules);
    const typeSet = new Set(selectedTypes);
    const tagSet = new Set(selectedTags);

    return new Map(
      screens.map((screen) => {
        const screenTags = tagByScreenId.get(screen.id) ?? [];
        const screenModule = screen.module_name?.trim();
        const screenType = screen.type.trim();
        const searchMatches =
          normalizedSearchQuery.length === 0 ||
          screen.name.toLowerCase().includes(normalizedSearchQuery) ||
          screen.class_name.toLowerCase().includes(normalizedSearchQuery);
        const moduleMatches = moduleSet.size === 0 || (screenModule ? moduleSet.has(screenModule) : false);
        const typeMatches = typeSet.size === 0 || typeSet.has(screenType);
        const tagMatches = tagSet.size === 0 || screenTags.some((tag) => tagSet.has(tag));
        return [screen.id, searchMatches && moduleMatches && typeMatches && tagMatches] as const;
      }),
    );
  }, [normalizedSearchQuery, screens, selectedModules, selectedTags, selectedTypes, tagByScreenId]);

  const visibleScreenCount = useMemo(
    () => screens.filter((screen) => matchesByScreenId.get(screen.id)).length,
    [matchesByScreenId, screens],
  );

  const firstMatchingScreen = useMemo(
    () => screens.find((screen) => matchesByScreenId.get(screen.id)),
    [matchesByScreenId, screens],
  );

  const activeFilterCount = selectedModules.length + selectedTypes.length + selectedTags.length;

  const selectedScreen = useMemo(
    () => screens.find((screen) => screen.id === selectedScreenId),
    [screens, selectedScreenId],
  );

  const selectedOutgoing = useMemo(
    () => edges.filter((edge) => edge.from_screen_id === selectedScreenId && edge.to_screen_id),
    [edges, selectedScreenId],
  );

  const selectedRouteTarget = selectedOutgoing[0]?.to_screen_id
    ? screens.find((screen) => screen.id === selectedOutgoing[0]?.to_screen_id)
    : undefined;
  const selectedRouteAction = selectedOutgoing[0]
    ? selectedOutgoing[0].description ?? selectedOutgoing[0].trigger_label ?? selectedOutgoing[0].trigger_selector ?? selectedOutgoing[0].trigger_type
    : undefined;

  const layout = useMemo(
    () =>
      buildGraphLayout(screens, edges, {
        activeScreenId: selectedScreenId,
        highlightedEdgeIds: routeEdgeIds,
        highlightedScreenIds: routeScreenIds,
      }),
    [edges, routeEdgeIds, routeScreenIds, screens, selectedScreenId],
  );

  const filteredLayout = useMemo(() => {
    return {
      nodes: layout.nodes.map((node) => {
        const matches = matchesByScreenId.get(node.screen.id) ?? true;
        return { ...node, matches };
      }),
      edges: layout.edges.map((item) => {
        const fromMatches = matchesByScreenId.get(item.from.screen.id) ?? true;
        const toMatches = item.to ? (matchesByScreenId.get(item.to.screen.id) ?? true) : false;
        const matches = fromMatches && toMatches;
        return { ...item, matches };
      }),
    };
  }, [layout, matchesByScreenId]);

  if (screens.length === 0) {
    return (
      <section className="panel graph-panel">
        <div className="panel-header">
          <div>
            <div className="section-title">Graph</div>
            <h2>Screen graph</h2>
          </div>
        </div>
        <div className="empty-state">Scan a project to visualize nodes and edges.</div>
      </section>
    );
  }

  function handleResetView() {
    setScale(1);
    setTranslate({ x: 0, y: 0 });
  }

  function focusNode(screenId: string) {
    const node = layout.nodes.find((item) => item.screen.id === screenId);
    if (!node) return;

    const centerX = node.x + node.width / 2;
    const centerY = node.y + node.height / 2;
    setTranslate({
      x: layout.width / 2 - centerX * scale,
      y: layout.height / 2 - centerY * scale,
    });
  }

  function handleClearFilters() {
    setSearchQuery('');
    setSelectedModules([]);
    setSelectedTypes([]);
    setSelectedTags([]);
    setHideNonMatches(false);
  }

  function handleClearSearch() {
    setSearchQuery('');
  }

  function handleSearchKeyDown(event: KeyboardEvent<HTMLInputElement>) {
    if (event.key !== 'Enter') return;
    event.preventDefault();

    if (!firstMatchingScreen) return;
    onSelectScreen(firstMatchingScreen.id);
    focusNode(firstMatchingScreen.id);
  }

  function handleWheel(event: WheelEvent<SVGSVGElement>) {
    event.preventDefault();
    const rect = event.currentTarget.getBoundingClientRect();
    const cursorX = event.clientX - rect.left;
    const cursorY = event.clientY - rect.top;
    const delta = event.deltaY < 0 ? 1.08 : 0.92;
    const nextScale = Math.max(MIN_SCALE, Math.min(MAX_SCALE, scale * delta));
    const worldX = (cursorX - translate.x) / scale;
    const worldY = (cursorY - translate.y) / scale;

    setScale(nextScale);
    setTranslate({
      x: cursorX - worldX * nextScale,
      y: cursorY - worldY * nextScale,
    });
  }

  function handlePointerDown(event: PointerEvent<SVGSVGElement>) {
    if (event.button !== 0) return;
    event.currentTarget.setPointerCapture(event.pointerId);
    panRef.current = {
      pointerId: event.pointerId,
      startX: event.clientX,
      startY: event.clientY,
      translateX: translate.x,
      translateY: translate.y,
      moved: false,
    };
  }

  function handlePointerMove(event: PointerEvent<SVGSVGElement>) {
    const pan = panRef.current;
    if (!pan || pan.pointerId !== event.pointerId) return;

    const deltaX = event.clientX - pan.startX;
    const deltaY = event.clientY - pan.startY;
    if (Math.abs(deltaX) + Math.abs(deltaY) > 2) {
      pan.moved = true;
    }

    setTranslate({
      x: pan.translateX + deltaX,
      y: pan.translateY + deltaY,
    });
  }

  function handlePointerUp(event: PointerEvent<SVGSVGElement>) {
    const pan = panRef.current;
    if (!pan || pan.pointerId !== event.pointerId) return;
    event.currentTarget.releasePointerCapture(event.pointerId);
  }

  function handleNodeClick(screenId: string) {
    const pan = panRef.current;
    if (pan?.moved) {
      panRef.current = null;
      return;
    }

    onSelectScreen(screenId);
    focusNode(screenId);
    panRef.current = null;
  }

  function handleBackgroundClick() {
    if (panRef.current?.moved) {
      panRef.current = null;
    }
  }

  return (
    <section className="panel graph-panel">
      <div className="panel-header graph-header">
        <div>
          <div className="section-title">Graph</div>
          <h2>Screen graph</h2>
          <p className="graph-summary">
            Showing <strong>{visibleScreenCount}</strong> of <strong>{screens.length}</strong> screens.
            Click a node to open detail and route preview.
          </p>
          <div className="graph-filter-summary">
            <span className="graph-filter-summary-item">
              Filters active: <strong>{activeFilterCount}</strong>
            </span>
            <span className="graph-filter-summary-item">
              Search <strong>{normalizedSearchQuery ? 'on' : 'off'}</strong>
            </span>
            <span className="graph-filter-summary-item">
              Module <strong>{selectedModules.length}</strong>
            </span>
            <span className="graph-filter-summary-item">
              Type <strong>{selectedTypes.length}</strong>
            </span>
            <span className="graph-filter-summary-item">
              Tag <strong>{selectedTags.length}</strong>
            </span>
          </div>
          <div className="graph-focus">
            <span className="graph-focus-pill">
              Selected: <strong>{selectedScreen?.name ?? 'none'}</strong>
            </span>
            <span className="graph-focus-pill">
              Route preview:{' '}
              <strong>
                {selectedRouteAction
                  ? `${selectedRouteAction}${selectedRouteTarget ? ` → ${selectedRouteTarget.name}` : ''}`
                  : 'no outgoing action'}
              </strong>
            </span>
          </div>
        </div>
        <div className="graph-legend">
          <span className="legend-item"><i className="legend-dot legend-dot-launcher" /> Launcher</span>
          <span className="legend-item"><i className="legend-dot legend-dot-selected" /> Selected</span>
          <span className="legend-item"><i className="legend-dot legend-dot-route" /> Route</span>
        </div>
      </div>

      <div className="graph-toolbar">
        <div className="graph-toolbar-group">
          <div className="graph-toolbar-label">Search</div>
          <div className="graph-search">
            <input
              className="graph-search-input"
              type="search"
              value={searchQuery}
              onChange={(event) => setSearchQuery(event.target.value)}
              placeholder="Search by screen name or class"
              onKeyDown={handleSearchKeyDown}
            />
            <button
              type="button"
              className="secondary-button graph-search-clear"
              onClick={handleClearSearch}
              disabled={!searchQuery}
            >
              Clear
            </button>
          </div>
        </div>

        <div className="graph-toolbar-group">
          <div className="graph-toolbar-label">Module</div>
          <div className="graph-chip-row">
            {facets.modules.length === 0 && <span className="graph-toolbar-hint">No module metadata yet.</span>}
            {facets.modules.map((moduleName) => (
              <button
                key={moduleName}
                type="button"
                className={`graph-chip ${selectedModules.includes(moduleName) ? 'active' : ''}`}
                onClick={() => setSelectedModules((current) => toggleValue(current, moduleName))}
              >
                {moduleName}
              </button>
            ))}
          </div>
        </div>

        <div className="graph-toolbar-group">
          <div className="graph-toolbar-label">Screen type</div>
          <div className="graph-chip-row">
            {facets.types.length === 0 && <span className="graph-toolbar-hint">No screen types found.</span>}
            {facets.types.map((type) => (
              <button
                key={type}
                type="button"
                className={`graph-chip ${selectedTypes.includes(type) ? 'active' : ''}`}
                onClick={() => setSelectedTypes((current) => toggleValue(current, type))}
              >
                {type}
              </button>
            ))}
          </div>
        </div>

        <div className="graph-toolbar-group">
          <div className="graph-toolbar-label">Tag</div>
          <div className="graph-chip-row">
            {facets.tags.length === 0 && <span className="graph-toolbar-hint">No derived tags yet.</span>}
            {facets.tags.map((tag) => (
              <button
                key={tag}
                type="button"
                className={`graph-chip ${selectedTags.includes(tag) ? 'active' : ''}`}
                onClick={() => setSelectedTags((current) => toggleValue(current, tag))}
              >
                {normalizeLabel(tag)}
              </button>
            ))}
          </div>
        </div>

        <div className="graph-toolbar-actions">
          <label className="graph-toggle">
            <input
              type="checkbox"
              checked={hideNonMatches}
              onChange={(event) => setHideNonMatches(event.target.checked)}
            />
            Hide non-matching
          </label>
          <button type="button" className="secondary-button" onClick={handleResetView}>
            Fit to screen
          </button>
          <button type="button" className="secondary-button" onClick={handleClearFilters}>
            Clear filters
          </button>
        </div>
      </div>

      <div className="graph-scroll">
        {hideNonMatches && visibleScreenCount === 0 ? (
          <div className="empty-state">No screens match the current filters or search query. Clear filters to bring the graph back.</div>
        ) : (
          <svg
            className="graph-svg"
            viewBox={`0 0 ${layout.width} ${layout.height}`}
            role="img"
            aria-label="NoMoreText screen graph"
            onWheel={handleWheel}
            onPointerDown={handlePointerDown}
            onPointerMove={handlePointerMove}
            onPointerUp={handlePointerUp}
            onPointerCancel={handlePointerUp}
            onClick={handleBackgroundClick}
          >
            <defs>
              <marker id="arrow" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse">
                <path d="M 0 0 L 10 5 L 0 10 z" className="graph-arrow" />
              </marker>
            </defs>

            <g transform={`translate(${translate.x} ${translate.y}) scale(${scale})`}>
              <g>
                {filteredLayout.edges.map((item) => {
                  if (hideNonMatches && !item.matches) {
                    return null;
                  }

                  const selected = routeEdgeIds.includes(item.edge.id);
                  return (
                    <path
                      key={item.edge.id}
                      d={item.d}
                      className={[
                        'graph-edge',
                        selected ? 'highlighted' : '',
                        item.matches ? '' : 'dimmed',
                      ]
                        .filter(Boolean)
                        .join(' ')}
                      markerEnd="url(#arrow)"
                    />
                  );
                })}
              </g>

              <g>
                {filteredLayout.nodes.map((node) => {
                  if (hideNonMatches && !node.matches) {
                    return null;
                  }

                  const selected = node.screen.id === selectedScreenId;
                  const route = routeScreenIds.includes(node.screen.id);
                  const launcher = node.screen.is_launcher || node.screen.entry_point;
                  return (
                    <g
                      key={node.screen.id}
                      transform={`translate(${node.x}, ${node.y})`}
                      className="graph-node-group"
                      onClick={() => handleNodeClick(node.screen.id)}
                      role="button"
                      tabIndex={0}
                    >
                      <rect
                        width={node.width}
                        height={node.height}
                        rx="20"
                        className={[
                          'graph-node',
                          selected ? 'selected' : '',
                          route ? 'route' : '',
                          launcher ? 'launcher' : '',
                          node.matches ? '' : 'dimmed',
                        ]
                          .filter(Boolean)
                          .join(' ')}
                      />
                      <text x="18" y="26" className="graph-node-title">
                        {node.screen.name}
                      </text>
                      <text x="18" y="49" className="graph-node-subtitle">
                        {node.screen.type} · {node.screen.confidence.toFixed(2)}
                      </text>
                      <text x="18" y="69" className="graph-node-path">
                        {node.screen.layout_path ?? node.screen.file_path.split('/').slice(-1)[0]}
                      </text>
                    </g>
                  );
                })}
              </g>
            </g>
          </svg>
        )}
      </div>
    </section>
  );
}
