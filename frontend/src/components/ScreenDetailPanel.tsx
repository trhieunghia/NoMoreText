import type { Edge, Screen, ViewComponent } from '../api/types';

type ScreenDetailPanelProps = {
  screen?: Screen;
  views: ViewComponent[];
  outgoing: Edge[];
  incoming: Edge[];
};

export function ScreenDetailPanel({ screen, views, outgoing, incoming }: ScreenDetailPanelProps) {
  if (!screen) {
    return (
      <section className="panel detail-panel">
        <div className="empty-state">Select a screen to inspect its details.</div>
      </section>
    );
  }

  return (
    <section className="panel detail-panel">
      <div className="panel-header">
        <div>
          <div className="section-title">Screen detail</div>
          <h2>{screen.name}</h2>
        </div>
        <div className="status-pill">{screen.screenshot_status}</div>
      </div>

      <div className="detail-grid">
        <div className="detail-block">
          <div className="detail-label">Class</div>
          <div className="detail-value">{screen.class_name}</div>
        </div>
        <div className="detail-block">
          <div className="detail-label">Layout</div>
          <div className="detail-value">{screen.layout_path ?? 'Unknown'}</div>
        </div>
        <div className="detail-block">
          <div className="detail-label">File</div>
          <div className="detail-value">{screen.file_path}</div>
        </div>
        <div className="detail-block">
          <div className="detail-label">Confidence</div>
          <div className="detail-value">{screen.confidence.toFixed(2)}</div>
        </div>
      </div>

      <div className="detail-section">
        <div className="section-title">Description</div>
        <p className="description-text">{screen.description ?? 'No summary yet. Run the analyzer or AI enrich step.'}</p>
      </div>

      <div className="detail-section">
        <div className="section-title">Views</div>
        <div className="chip-list">
          {views.length === 0 && <div className="empty-state compact">No views extracted yet.</div>}
          {views.map((view) => (
            <article key={view.id} className="chip-card">
              <strong>{view.resource_id ?? view.view_type}</strong>
              <span>{view.text ?? view.content_description ?? 'No label'}</span>
              <small>{view.behavior_summary ?? 'Interactive behavior pending.'}</small>
            </article>
          ))}
        </div>
      </div>

      <div className="split-columns">
        <div>
          <div className="section-title">Outgoing actions</div>
          <div className="edge-list">
            {outgoing.length === 0 && <div className="empty-state compact">No outgoing edges yet.</div>}
            {outgoing.map((edge) => (
              <div key={edge.id} className="edge-row">
                <strong>{edge.trigger_type}</strong>
                <span>{edge.description ?? edge.trigger_label ?? edge.trigger_selector ?? 'Unresolved action'}</span>
              </div>
            ))}
          </div>
        </div>
        <div>
          <div className="section-title">Incoming routes</div>
          <div className="edge-list">
            {incoming.length === 0 && <div className="empty-state compact">No incoming edges yet.</div>}
            {incoming.map((edge) => (
              <div key={edge.id} className="edge-row">
                <strong>{edge.from_screen_id}</strong>
                <span>{edge.trigger_type}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

