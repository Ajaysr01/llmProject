"""Document upload and management API routes."""
import os
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.database import crud
from app.schemas.schemas import DocumentCreate, DocumentResponse
from app.ingestion.processor import save_uploaded_file, process_document
from app.rag.vector_store import delete_document_chunks

logger = logging.getLogger(__name__)

router = APIRouter(tags=["documents"])

ALLOWED_EXTENSIONS = {"pdf", "docx", "xlsx"}
ALLOWED_MIMETYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "application/octet-stream",  # generic fallback
}


def get_file_type(filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: .{ext}. Allowed: pdf, docx, xlsx")
    return ext


@router.post("/api/projects/{project_id}/documents", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    project_id: int,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    reporting_week: str = Form(None),
    db: Session = Depends(get_db),
):
    # Validate project exists
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # Validate file type
    file_type = get_file_type(file.filename)

    # Read file data
    file_data = await file.read()
    if len(file_data) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Save file
    try:
        file_path = save_uploaded_file(file_data, file.filename, project_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Create document record
    doc = crud.create_document(db, DocumentCreate(
        project_id=project_id,
        filename=file.filename,
        file_path=file_path,
        file_type=file_type,
        reporting_week=reporting_week,
        processing_status="uploaded",
    ))

    # Process in background
    background_tasks.add_task(process_document, db, doc.id, project_id)

    return doc


@router.get("/api/projects/{project_id}/documents", response_model=List[DocumentResponse])
def list_documents(project_id: int, db: Session = Depends(get_db)):
    project = crud.get_project(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return crud.get_project_documents(db, project_id)


@router.get("/api/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    doc = crud.get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/api/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db)):
    doc = crud.get_document(db, document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    project_id = doc.project_id

    # Remove from ChromaDB
    delete_document_chunks(project_id, document_id)

    # Remove file
    try:
        if os.path.exists(doc.file_path):
            os.remove(doc.file_path)
    except Exception as e:
        logger.warning(f"Could not delete file {doc.file_path}: {e}")

    # Delete from DB (cascades to updates)
    crud.delete_document(db, document_id)
