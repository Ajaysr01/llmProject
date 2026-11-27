"""Document ingestion orchestrator."""
import os
import uuid
import logging
from pathlib import Path
from typing import Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database import crud
from app.schemas.schemas import ProjectUpdateCreate
from app.ingestion.extractor import extract_text, guess_reporting_week
from app.ingestion.chunker import chunk_text
from app.rag.vector_store import add_chunks, delete_document_chunks
from app.agents.update_extraction import update_extraction_node, parse_llm_json
from app.agents.prompts import UPDATE_EXTRACTION_PROMPT
from app.core.llm import get_llm

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {"pdf", "docx", "xlsx"}
MAX_SIZE = settings.max_upload_size_bytes


def save_uploaded_file(file_data: bytes, filename: str, project_id: int) -> str:
    """Save uploaded file with a sanitized name. Returns file path."""
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: .{ext}")
    if len(file_data) > MAX_SIZE:
        raise ValueError(f"File exceeds maximum size of {settings.max_upload_size_mb}MB")

    # Generate safe filename
    safe_name = f"proj{project_id}_{uuid.uuid4().hex[:8]}_{Path(filename).stem[:50]}.{ext}"
    upload_dir = Path(settings.upload_dir) / str(project_id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / safe_name

    with open(file_path, "wb") as f:
        f.write(file_data)

    return str(file_path)


def process_document(db: Session, document_id: int, project_id: int) -> None:
    """
    Full ingestion pipeline for a document:
    1. Extract text
    2. Determine reporting week
    3. Chunk and embed
    4. Store in ChromaDB
    5. Extract structured updates via LLM
    6. Persist updates in SQLite
    """
    doc = crud.get_document(db, document_id)
    if not doc:
        logger.error(f"Document {document_id} not found.")
        return

    # Update status to processing
    crud.update_document_status(db, document_id, "processing")

    try:
        # 1. Extract text
        text, page_count = extract_text(doc.file_path, doc.file_type)
        if not text.strip():
            raise ValueError("Document produced no extractable text.")

        # 2. Determine reporting week
        reporting_week = doc.reporting_week or guess_reporting_week(text)

        # 3. Chunk text
        chunks = chunk_text(text, chunk_size=600, overlap=90, metadata={
            "project_id": str(project_id),
            "document_id": str(document_id),
            "filename": doc.filename,
        })

        # 4. Store in ChromaDB
        add_chunks(chunks, project_id=project_id, document_id=document_id,
                   filename=doc.filename, reporting_week=reporting_week)

        # 5. Extract structured updates via LLM
        llm = get_llm(temperature=0.05)
        truncated_text = text[:12000]
        prompt = UPDATE_EXTRACTION_PROMPT.format(
            project_name=f"Project {project_id}",
            reporting_period=reporting_week or "Unknown",
            filename=doc.filename,
            document_text=truncated_text,
        )

        response = llm.invoke(prompt)
        result = parse_llm_json(response.content)
        updates = result.get("updates", [])

        # 6. Persist updates
        saved_count = 0
        for u in updates:
            evidence = u.get("evidence") or {}
            try:
                crud.create_project_update(db, ProjectUpdateCreate(
                    project_id=project_id,
                    source_id=document_id,
                    reporting_week=reporting_week,
                    event_date=u.get("event_date"),
                    event_type=u.get("event_type", "general_update"),
                    category=u.get("category"),
                    description=u.get("description", ""),
                    metric_name=u.get("metric_name"),
                    previous_value=u.get("previous_value"),
                    current_value=u.get("current_value"),
                    impact=u.get("impact"),
                    severity=u.get("severity"),
                    evidence_filename=evidence.get("filename", doc.filename),
                    evidence_page=evidence.get("page"),
                ))
                saved_count += 1
            except Exception as e:
                logger.warning(f"Failed to save update: {e}")

        # 7. Update document status
        crud.update_document_status(
            db, document_id, "processed",
            extracted_text=text,
            page_count=page_count,
            reporting_week=reporting_week,
        )
        logger.info(f"Document {document_id} processed: {saved_count} updates saved.")

    except Exception as e:
        logger.error(f"Document {document_id} processing failed: {e}")
        crud.update_document_status(
            db, document_id, "failed",
            error_message=str(e),
        )
