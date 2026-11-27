"""Digest generation service: orchestrates the LangGraph workflow and persists results."""
import logging
from datetime import datetime, date
from typing import Optional, List
from sqlalchemy.orm import Session

from app.database import crud
from app.schemas.schemas import WeeklyDigestCreate, DigestSourceCreate
from app.agents.workflow import run_digest_workflow

logger = logging.getLogger(__name__)


def week_string(dt: date) -> str:
    """Return ISO week string like 2026-W47 for a given date."""
    iso = dt.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def generate_digest(
    db: Session,
    project_id: int,
    week_start: str,
    week_end: str,
    reporting_week: Optional[str] = None,
    document_ids: Optional[List[int]] = None,
    force_regenerate: bool = False,
) -> dict:
    """
    Orchestrate digest generation for a project and reporting period.
    Returns the saved WeeklyDigest record as a dict.
    """
    # Determine reporting week if not provided
    if not reporting_week:
        try:
            dt = datetime.strptime(week_start, "%Y-%m-%d").date()
            reporting_week = week_string(dt)
        except ValueError:
            reporting_week = "Unknown"

    # Check for existing digest
    existing = crud.get_digest_by_week(db, project_id, reporting_week)
    if existing and not force_regenerate:
        # Return existing completed digest
        if existing.status == "completed":
            return {"digest": existing, "reused": True}
        # If failed or generating, we can re-attempt

    # Get project
    project = crud.get_project(db, project_id)
    if not project:
        raise ValueError(f"Project {project_id} not found.")

    # Determine version
    version = 1
    if existing:
        version = (existing.version or 1) + 1

    # Create digest record (status=generating)
    digest_create = WeeklyDigestCreate(
        project_id=project_id,
        week_start=week_start,
        week_end=week_end,
        reporting_week=reporting_week,
        status="generating",
        version=version,
    )
    digest = crud.create_digest(db, digest_create)

    try:
        # Gather documents for this period
        all_docs = crud.get_project_documents(db, project_id)
        if document_ids:
            all_docs = [d for d in all_docs if d.id in document_ids]
        else:
            # Filter by reporting week if possible
            week_docs = [d for d in all_docs if d.reporting_week == reporting_week]
            # If no week-specific docs, include all processed docs
            current_docs = week_docs if week_docs else [d for d in all_docs if d.processing_status == "processed"]

        current_docs = [d for d in current_docs if d.processing_status == "processed"]

        if not current_docs:
            raise ValueError(
                f"No processed documents found for period {reporting_week}. "
                "Please upload and process documents before generating a digest."
            )

        # Build document text map
        doc_text_map = {d.id: (d.extracted_text or "") for d in current_docs}
        current_docs_data = [
            {
                "id": d.id,
                "filename": d.filename,
                "file_type": d.file_type,
                "reporting_week": d.reporting_week,
                "page_count": d.page_count,
            }
            for d in current_docs
        ]

        # Gather historical updates (exclude current week)
        historical = crud.get_historical_updates(db, project_id, exclude_week=reporting_week)
        historical_data = [
            {
                "id": u.id,
                "reporting_week": u.reporting_week,
                "event_type": u.event_type,
                "category": u.category,
                "description": u.description,
                "metric_name": u.metric_name,
                "previous_value": u.previous_value,
                "current_value": u.current_value,
                "severity": u.severity,
                "source_filename": u.evidence_filename,
            }
            for u in historical
        ]

        # Run LangGraph workflow
        result = run_digest_workflow(
            project_id=project_id,
            project_name=project.name,
            project_location=project.location or "Not specified",
            reporting_period=reporting_week,
            week_start=week_start,
            week_end=week_end,
            current_documents=current_docs_data,
            document_text_map=doc_text_map,
            historical_updates=historical_data,
        )

        final_digest = result.get("final_digest")
        if not final_digest:
            raise ValueError(
                "Agent workflow produced no digest. Errors: " +
                "; ".join(result.get("processing_errors", ["Unknown error"]))
            )

        executive_summary = final_digest.get("executive_summary", "")

        # Save digest sources
        for doc in current_docs:
            crud.add_digest_source(db, DigestSourceCreate(
                digest_id=digest.id,
                source_id=doc.id,
                evidence_reference=f"{doc.filename} ({doc.reporting_week or 'unknown period'})",
            ))

        # Mark digest as completed
        updated = crud.update_digest(
            db, digest.id,
            status="completed",
            executive_summary=executive_summary,
            digest_content=final_digest,
        )

        return {"digest": updated, "reused": False}

    except Exception as e:
        logger.error(f"Digest generation failed: {e}")
        crud.update_digest(
            db, digest.id,
            status="failed",
            error_message=str(e),
        )
        raise
