from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.run_repository import RunRepository
from app.schemas.flow import FlowGenerateRequest, FlowGenerateResponse

router = APIRouter(prefix="/flows", tags=["flows"])


@router.post("/generate", response_model=FlowGenerateResponse)
def generate_flow(payload: FlowGenerateRequest, db: Session = Depends(get_db)) -> FlowGenerateResponse:
    run_repo = RunRepository(db)
    run = run_repo.create(
        project_id=payload.project_id,
        flow_type=payload.flow_type,
        status="queued",
        selected_screen_ids_json="[]",
    )
    return FlowGenerateResponse(run_id=run.id, yaml_path=run.yaml_path)
