from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.project_repository import ProjectRepository
from app.services.scan_service import ScanService
from app.schemas.project import ProjectCreate, ProjectRead, ProjectUpdate
from app.schemas.scan import ScanResponse

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectRead])
def list_projects(db: Session = Depends(get_db)) -> list[ProjectRead]:
    repo = ProjectRepository(db)
    return repo.list(limit=500)


@router.post("", response_model=ProjectRead)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)) -> ProjectRead:
    repo = ProjectRepository(db)
    existing = repo.get_by_root_path(payload.root_path)
    if existing is not None:
        return existing
    return repo.create(
        name=payload.name,
        root_path=payload.root_path,
        package_name=payload.package_name,
        app_id=payload.app_id,
        notes=payload.notes,
        status="active",
    )


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: str, db: Session = Depends(get_db)) -> ProjectRead:
    repo = ProjectRepository(db)
    project = repo.get(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project not found: {project_id}")
    return project


@router.patch("/{project_id}", response_model=ProjectRead)
def update_project(project_id: str, payload: ProjectUpdate, db: Session = Depends(get_db)) -> ProjectRead:
    repo = ProjectRepository(db)
    project = repo.update(project_id, **payload.model_dump(exclude_unset=True))
    if project is None:
        raise HTTPException(status_code=404, detail=f"Project not found: {project_id}")
    return project


@router.delete("/{project_id}")
def delete_project(project_id: str, db: Session = Depends(get_db)) -> dict[str, bool]:
    repo = ProjectRepository(db)
    deleted = repo.delete(project_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Project not found: {project_id}")
    return {"deleted": True}


@router.post("/{project_id}/scan", response_model=ScanResponse)
def scan_project(project_id: str, db: Session = Depends(get_db)) -> ScanResponse:
    service = ScanService(db)
    try:
        result = service.scan_project(project_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return ScanResponse(
        project_id=project_id,
        scan_id=str(result["scan_id"]),
        status=str(result["status"]),
        file_count=int(result["file_count"]),
        screen_count=int(result["screen_count"]),
        edge_count=int(result["edge_count"]),
    )
