import type { FormEvent } from 'react';

import type { Project } from '../api/types';

type ProjectPanelProps = {
  projects: Project[];
  activeProjectId: string;
  onSelectProject: (projectId: string) => void;
  onCreateProject: (payload: { name: string; root_path: string }) => void;
  onScanProject: (projectId: string) => void;
  creating: boolean;
  scanning: boolean;
};

export function ProjectPanel({
  projects,
  activeProjectId,
  onSelectProject,
  onCreateProject,
  onScanProject,
  creating,
  scanning,
}: ProjectPanelProps) {
  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const formData = new FormData(form);
    const name = String(formData.get('name') ?? '').trim();
    const rootPath = String(formData.get('rootPath') ?? '').trim();
    if (!name || !rootPath) return;
    onCreateProject({ name, root_path: rootPath });
    form.reset();
  }

  return (
    <aside className="panel sidebar">
      <div className="sidebar-heading">
        <div className="brand-mark">NMT</div>
        <div>
          <h1>NoMoreText</h1>
          <p>Local intelligence for screen mapping and Maestro flows.</p>
        </div>
      </div>

      <div className="section-title">Projects</div>
      <div className="project-list">
        {projects.length === 0 && <div className="empty-state">No projects yet. Create one below.</div>}
        {projects.map((project) => (
          <button
            key={project.id}
            type="button"
            className={`project-item ${project.id === activeProjectId ? 'active' : ''}`}
            onClick={() => onSelectProject(project.id)}
          >
            <span>{project.name}</span>
            <small>{project.status}</small>
          </button>
        ))}
      </div>

      <button
        type="button"
        className="primary-button"
        onClick={() => activeProjectId && onScanProject(activeProjectId)}
        disabled={!activeProjectId || scanning}
      >
        {scanning ? 'Scanning...' : 'Scan active project'}
      </button>

      <form className="project-form" onSubmit={handleSubmit}>
        <div className="section-title">Add Project</div>
        <label>
          Name
          <input name="name" placeholder="My Android app" />
        </label>
        <label>
          Root path
          <input name="rootPath" placeholder="/Users/me/project" />
        </label>
        <button className="primary-button" type="submit" disabled={creating}>
          {creating ? 'Creating...' : 'Create project'}
        </button>
      </form>
    </aside>
  );
}
