import type { Edge, Screen } from '../api/types';
import { buildYamlPreview, findPath, type RouteStep } from '../lib/graph';

type RoutePanelProps = {
  screens: Screen[];
  edges: Edge[];
  fromScreenId: string;
  toScreenId: string;
  onFromChange: (screenId: string) => void;
  onToChange: (screenId: string) => void;
};

export function RoutePanel({
  screens,
  edges,
  fromScreenId,
  toScreenId,
  onFromChange,
  onToChange,
}: RoutePanelProps) {
  const route = findPath(screens, edges, fromScreenId, toScreenId);
  const yaml = buildYamlPreview(route);

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <div className="section-title">Route guidance</div>
          <h2>Path between screens</h2>
        </div>
      </div>

      <div className="route-selectors">
        <label>
          From
          <select value={fromScreenId} onChange={(event) => onFromChange(event.target.value)}>
            <option value="">Select source</option>
            {screens.map((screen) => (
              <option key={screen.id} value={screen.id}>
                {screen.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          To
          <select value={toScreenId} onChange={(event) => onToChange(event.target.value)}>
            <option value="">Select target</option>
            {screens.map((screen) => (
              <option key={screen.id} value={screen.id}>
                {screen.name}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div className="route-flow">
        {route.length === 0 && <div className="empty-state">No route found yet. Select two connected screens.</div>}
        {route.map((step, index) => (
          <div key={`${step.screenId}-${index}`} className="route-step">
            <span className="route-index">{index + 1}</span>
            <div>
              <strong>{step.screenName}</strong>
              <small>{step.action ? `via ${step.action}` : 'start'}</small>
            </div>
          </div>
        ))}
      </div>

      <div className="yaml-block">
        <div className="section-title">Maestro YAML preview</div>
        <pre>{yaml}</pre>
      </div>
    </section>
  );
}

