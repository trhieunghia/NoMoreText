import type { Screen } from '../api/types';

type ScreenListPanelProps = {
  screens: Screen[];
  selectedScreenId: string;
  query: string;
  onQueryChange: (value: string) => void;
  onSelectScreen: (screenId: string) => void;
};

export function ScreenListPanel({
  screens,
  selectedScreenId,
  query,
  onQueryChange,
  onSelectScreen,
}: ScreenListPanelProps) {
  const filtered = screens.filter((screen) =>
    [screen.name, screen.class_name, screen.file_path, screen.type].some((value) =>
      value.toLowerCase().includes(query.toLowerCase()),
    ),
  );

  return (
    <section className="panel">
      <div className="panel-header">
        <div>
          <div className="section-title">Screens</div>
          <h2>Screen inventory</h2>
        </div>
        <input
          className="search-input"
          value={query}
          onChange={(event) => onQueryChange(event.target.value)}
          placeholder="Search screens..."
        />
      </div>

      <div className="screen-list">
        {filtered.length === 0 && <div className="empty-state">No screens matched the filter.</div>}
        {filtered.map((screen) => (
          <button
            key={screen.id}
            type="button"
            className={`screen-row ${screen.id === selectedScreenId ? 'selected' : ''}`}
            onClick={() => onSelectScreen(screen.id)}
          >
            <div className="screen-row-main">
              <strong>{screen.name}</strong>
              <span>{screen.class_name}</span>
            </div>
            <div className="screen-row-meta">
              <span>{screen.type}</span>
              <span>{screen.confidence.toFixed(2)}</span>
            </div>
          </button>
        ))}
      </div>
    </section>
  );
}
