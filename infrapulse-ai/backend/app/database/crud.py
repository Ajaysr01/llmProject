from datetime import datetime
from typing import Optional, List
from sqlalchemy.orm import Session
from app.database.models import Project, Document, ProjectUpdate, WeeklyDigest, DigestSource
from app.schemas.schemas import (
    ProjectCreate, ProjectUpdate as ProjectUpdateSchema,
    DocumentCreate, ProjectUpdateCreate,
    WeeklyDigestCreate, DigestSourceCreate,
)


# ─── Projects ────────────────────────────────────────────────────────────────

def create_project(db: Session, data: ProjectCreate) -> Project:
    project = Project(**data.model_dump())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_project(db: Session, project_id: int) -> Optional[Project]:
    return db.query(Project).filter(Project.id == project_id).first()


def get_projects(db: Session, skip: int = 0, limit: int = 100) -> List[Project]:
    return db.query(Project).offset(skip).limit(limit).all()


def update_project(db: Session, project_id: int, data: ProjectUpdateSchema) -> Optional[Project]:
    project = get_project(db, project_id)
    if not project:
        return None
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    project.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> bool:
    project = get_project(db, project_id)
    if not project:
        return False
    db.delete(project)
    db.commit()
    return True


# ─── Documents ────────────────────────────────────────────────────────────────

def create_document(db: Session, data: DocumentCreate) -> Document:
    doc = Document(**data.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


def get_document(db: Session, document_id: int) -> Optional[Document]:
    return db.query(Document).filter(Document.id == document_id).first()


def get_project_documents(db: Session, project_id: int) -> List[Document]:
    return db.query(Document).filter(Document.project_id == project_id).order_by(Document.uploaded_at.desc()).all()


def update_document_status(
    db: Session, document_id: int, status: str,
    extracted_text: Optional[str] = None,
    page_count: Optional[int] = None,
    reporting_week: Optional[str] = None,
    error_message: Optional[str] = None
) -> Optional[Document]:
    doc = get_document(db, document_id)
    if not doc:
        return None
    doc.processing_status = status
    if extracted_text is not None:
        doc.extracted_text = extracted_text
    if page_count is not None:
        doc.page_count = page_count
    if reporting_week is not None:
        doc.reporting_week = reporting_week
    if error_message is not None:
        doc.error_message = error_message
    db.commit()
    db.refresh(doc)
    return doc


def delete_document(db: Session, document_id: int) -> bool:
    doc = get_document(db, document_id)
    if not doc:
        return False
    db.delete(doc)
    db.commit()
    return True


# ─── Project Updates ─────────────────────────────────────────────────────────

def create_project_update(db: Session, data: ProjectUpdateCreate) -> ProjectUpdate:
    update = ProjectUpdate(**data.model_dump())
    db.add(update)
    db.commit()
    db.refresh(update)
    return update


def get_project_updates(
    db: Session, project_id: int,
    reporting_week: Optional[str] = None
) -> List[ProjectUpdate]:
    q = db.query(ProjectUpdate).filter(ProjectUpdate.project_id == project_id)
    if reporting_week:
        q = q.filter(ProjectUpdate.reporting_week == reporting_week)
    return q.order_by(ProjectUpdate.created_at.desc()).all()


def get_historical_updates(
    db: Session, project_id: int,
    exclude_week: Optional[str] = None
) -> List[ProjectUpdate]:
    q = db.query(ProjectUpdate).filter(ProjectUpdate.project_id == project_id)
    if exclude_week:
        q = q.filter(ProjectUpdate.reporting_week != exclude_week)
    return q.order_by(ProjectUpdate.reporting_week.desc()).all()


def delete_updates_for_document(db: Session, document_id: int) -> int:
    deleted = db.query(ProjectUpdate).filter(ProjectUpdate.source_id == document_id).delete()
    db.commit()
    return deleted


# ─── Weekly Digests ──────────────────────────────────────────────────────────

def create_digest(db: Session, data: WeeklyDigestCreate) -> WeeklyDigest:
    digest = WeeklyDigest(**data.model_dump())
    db.add(digest)
    db.commit()
    db.refresh(digest)
    return digest


def get_digest(db: Session, digest_id: int) -> Optional[WeeklyDigest]:
    return db.query(WeeklyDigest).filter(WeeklyDigest.id == digest_id).first()


def get_project_digests(db: Session, project_id: int) -> List[WeeklyDigest]:
    return (
        db.query(WeeklyDigest)
        .filter(WeeklyDigest.project_id == project_id)
        .order_by(WeeklyDigest.created_at.desc())
        .all()
    )


def get_digest_by_week(db: Session, project_id: int, reporting_week: str) -> Optional[WeeklyDigest]:
    return (
        db.query(WeeklyDigest)
        .filter(WeeklyDigest.project_id == project_id, WeeklyDigest.reporting_week == reporting_week)
        .order_by(WeeklyDigest.version.desc())
        .first()
    )


def update_digest(
    db: Session, digest_id: int,
    status: str,
    executive_summary: Optional[str] = None,
    digest_content: Optional[dict] = None,
    error_message: Optional[str] = None,
) -> Optional[WeeklyDigest]:
    digest = get_digest(db, digest_id)
    if not digest:
        return None
    digest.status = status
    if executive_summary is not None:
        digest.executive_summary = executive_summary
    if digest_content is not None:
        digest.digest_content = digest_content
    if error_message is not None:
        digest.error_message = error_message
    db.commit()
    db.refresh(digest)
    return digest


def add_digest_source(db: Session, data: DigestSourceCreate) -> DigestSource:
    source = DigestSource(**data.model_dump())
    db.add(source)
    db.commit()
    db.refresh(source)
    return source


# ─── Dashboard Stats ─────────────────────────────────────────────────────────

def get_dashboard_stats(db: Session) -> dict:
    total_projects = db.query(Project).count()
    total_documents = db.query(Document).filter(Document.processing_status == "processed").count()
    total_digests = db.query(WeeklyDigest).filter(WeeklyDigest.status == "completed").count()
    high_risk_updates = (
        db.query(ProjectUpdate)
        .filter(ProjectUpdate.severity == "high")
        .count()
    )
    return {
        "total_projects": total_projects,
        "documents_processed": total_documents,
        "weekly_digests_generated": total_digests,
        "high_risk_items": high_risk_updates,
    }
