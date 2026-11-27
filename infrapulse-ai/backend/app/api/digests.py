"""Digest generation, retrieval, comparison, and PDF download API."""
import logging
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from fastapi.responses import StreamingResponse
import io
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database import crud
from app.schemas.schemas import (
    DigestResponse, DigestGenerateRequest, DigestCompareRequest
)
from app.services.digest_service import generate_digest
from app.services.report_service import generate_digest_pdf

logger = logging.getLogger(__name__)
router = APIRouter(tags=["digests"])


@router.post("/api/projects/{project_id}/digests/generate", response_model=DigestResponse)
def trigger_digest_generation(
    project_id: int,
    request: DigestGenerateRequest,
    db: Session = Depends(get_db),
):
    """Generate a weekly digest synchronously."""
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    try:
        result = generate_digest(
            db=db,
            project_id=project_id,
            week_start=request.week_start,
            week_end=request.week_end,
            reporting_week=request.reporting_week,
            document_ids=request.document_ids,
            force_regenerate=request.force_regenerate,
        )
        digest = result["digest"]
        return digest
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Digest generation error: {e}")
        raise HTTPException(status_code=500, detail=f"Digest generation failed: {str(e)}")


@router.get("/api/projects/{project_id}/digests", response_model=List[DigestResponse])
def list_digests(project_id: int, db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_project_digests(db, project_id)


@router.get("/api/projects/{project_id}/digests/{digest_id}", response_model=DigestResponse)
def get_digest(project_id: int, digest_id: int, db: Session = Depends(get_db)):
    digest = crud.get_digest(db, digest_id)
    if not digest or digest.project_id != project_id:
        raise HTTPException(status_code=404, detail="Digest not found")
    return digest


@router.post("/api/projects/{project_id}/digests/compare")
def compare_digests(
    project_id: int,
    request: DigestCompareRequest,
    db: Session = Depends(get_db),
):
    """Compare two digests for the same project."""
    digest_a = crud.get_digest(db, request.digest_id_a)
    digest_b = crud.get_digest(db, request.digest_id_b)

    if not digest_a or digest_a.project_id != project_id:
        raise HTTPException(status_code=404, detail="Digest A not found")
    if not digest_b or digest_b.project_id != project_id:
        raise HTTPException(status_code=404, detail="Digest B not found")

    # Ensure a is older than b for meaningful comparison
    a_content = digest_a.digest_content or {}
    b_content = digest_b.digest_content or {}

    # Build comparison object
    comparison = {
        "period_a": {"reporting_week": digest_a.reporting_week, "week_start": digest_a.week_start, "week_end": digest_a.week_end},
        "period_b": {"reporting_week": digest_b.reporting_week, "week_start": digest_b.week_start, "week_end": digest_b.week_end},
        "status_change": {
            "period_a": a_content.get("overall_project_status", {}),
            "period_b": b_content.get("overall_project_status", {}),
        },
        "new_risks_in_b": [
            r for r in b_content.get("new_and_escalating_risks", [])
        ],
        "resolved_issues": [],  # Would need deeper comparison
        "developments_a": a_content.get("key_developments", []),
        "developments_b": b_content.get("key_developments", []),
        "unresolved_a": a_content.get("unresolved_issues", []),
        "unresolved_b": b_content.get("unresolved_issues", []),
    }

    return comparison


@router.get("/api/digests/{digest_id}/download")
def download_digest_pdf(digest_id: int, db: Session = Depends(get_db)):
    """Generate and stream a PDF for a digest."""
    digest = crud.get_digest(db, digest_id)
    if not digest:
        raise HTTPException(status_code=404, detail="Digest not found")
    if digest.status != "completed" or not digest.digest_content:
        raise HTTPException(status_code=400, detail="Digest is not ready for download.")

    project = crud.get_project(db, digest.project_id)

    try:
        pdf_bytes = generate_digest_pdf(
            project_name=project.name if project else "Unknown Project",
            project_location=project.location or "Not specified" if project else "Not specified",
            reporting_period=digest.reporting_week or "Unknown",
            week_start=digest.week_start,
            week_end=digest.week_end,
            digest_content=digest.digest_content,
            generated_at=digest.created_at,
        )
    except Exception as e:
        logger.error(f"PDF generation failed: {e}")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")

    filename = f"infrapulse_digest_{digest.reporting_week or digest_id}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
