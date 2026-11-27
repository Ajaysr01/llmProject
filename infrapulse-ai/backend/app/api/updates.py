"""Project updates retrieval API."""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database import crud
from app.schemas.schemas import ProjectUpdateResponse

router = APIRouter(tags=["updates"])


@router.get("/api/projects/{project_id}/updates", response_model=List[ProjectUpdateResponse])
def get_project_updates(
    project_id: int,
    reporting_week: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_project_updates(db, project_id, reporting_week=reporting_week)


@router.get("/api/projects/{project_id}/changes")
def get_project_changes(
    project_id: int,
    current_week: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Return current and historical updates for client-side comparison."""
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    current = crud.get_project_updates(db, project_id, reporting_week=current_week)
    historical = crud.get_historical_updates(db, project_id, exclude_week=current_week)

    return {
        "current_week": current_week,
        "current_updates": [u.__dict__ for u in current if not u.__dict__.get("_sa_instance_state")],
        "historical_updates": [u.__dict__ for u in historical if not u.__dict__.get("_sa_instance_state")],
    }
