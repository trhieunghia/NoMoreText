import type { Screen } from '../api/types';
import { buildYamlPreview } from '../lib/graph';

type FlowBuilderPanelProps = {
  screens: Screen[];
  selectedIds: string[];
  onToggle: (screenId: string) => void;
  onGenerate: () => void;
  generating: boolean;
};

export function FlowBuilderPanel({ screens, selectedIds, onToggle, onGenerate, generating }: FlowBuilderPanelProps) {
  const selectedScreens = screens.filter((screen) => selectedIds.includes(screen.id));
  const previewRoute = selectedScreens.map((screen) => ({ screenId: screen.id, screenName: screen.name }));
  const yaml = buildYamlPreview(previewRoute);

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <div className="section-title">Flow builder</div>
          <h2>Pick screens to create a flow</h2>
        </div>
      </div>

      <div className="flow-builder-grid">
        {screens.map((screen) => {
          const selected = selectedIds.includes(screen.id);
          return (
            <button
              key={screen.id}
              type="button"
              className={`flow-chip ${selected ? 'selected' : ''}`}
              onClick={() => onToggle(screen.id)}
            >
              {screen.name}
            </button>
          );
        })}
      </div>

      <div className="detail-section">
        <div className="section-title">Selected flow</div>
        <div className="flow-summary">
          {selectedScreens.length === 0 && <div className="empty-state compact">No screens selected.</div>}
          {selectedScreens.map((screen, index) => (
            <span key={screen.id} className="flow-summary-item">
              {index + 1}. {screen.name}
            </span>
          ))}
        </div>
      </div>

      <button className="primary-button" type="button" onClick={onGenerate} disabled={generating || selectedScreens.length < 2}>
        {generating ? 'Generating...' : 'Generate flow run'}
      </button>

      <div className="yaml-block">
        <div className="section-title">Exportable YAML</div>
        <pre>{yaml}</pre>
      </div>
    </section>
  );
}
