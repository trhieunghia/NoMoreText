from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(prefix="/maestro", tags=["maestro"])


@router.post("/generate")
def generate_yaml(project_id: str, db: Session = Depends(get_db)) -> dict[str, str]:
    return {"project_id": project_id, "yaml_path": ""}


@router.post("/run")
def run_flow(flow_run_id: str, db: Session = Depends(get_db)) -> dict[str, str]:
    return {"flow_run_id": flow_run_id, "status": "queued"}

