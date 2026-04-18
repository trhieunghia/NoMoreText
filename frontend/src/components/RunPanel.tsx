import type { FlowRun } from '../api/types';

type RunPanelProps = {
  runs: FlowRun[];
};

export function RunPanel({ runs }: RunPanelProps) {
  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <div className="section-title">Runs</div>
          <h2>Maestro executions</h2>
        </div>
      </div>

      <div className="run-list">
        {runs.length === 0 && <div className="empty-state">No runs yet. Generate a flow to create one.</div>}
        {runs.map((run) => (
          <article key={run.id} className="run-card">
            <div className="run-card-top">
              <strong>{run.flow_type}</strong>
              <span className={`status-pill status-${run.status}`}>{run.status}</span>
            </div>
            <div className="run-meta">
              <span>{run.name ?? 'Unnamed run'}</span>
              <span>{run.yaml_path ?? 'No YAML yet'}</span>
            </div>
            {run.error_message && <p className="error-text">{run.error_message}</p>}
          </article>
        ))}
      </div>
    </section>
  );
}

