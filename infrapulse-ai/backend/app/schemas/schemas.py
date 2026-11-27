from datetime import datetime
from typing import Optional, List, Any, Dict
from pydantic import BaseModel, Field, field_validator


# ─── Project Schemas ──────────────────────────────────────────────────────────

class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    planned_completion: Optional[datetime] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    location: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    planned_completion: Optional[datetime] = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    location: Optional[str]
    description: Optional[str]
    budget: Optional[float]
    planned_completion: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ─── Document Schemas ─────────────────────────────────────────────────────────

class DocumentCreate(BaseModel):
    project_id: int
    filename: str
    file_path: str
    file_type: str
    reporting_week: Optional[str] = None
    reporting_start: Optional[datetime] = None
    reporting_end: Optional[datetime] = None
    extracted_text: Optional[str] = None
    processing_status: str = "uploaded"


class DocumentResponse(BaseModel):
    id: int
    project_id: int
    filename: str
    file_type: str
    reporting_week: Optional[str]
    processing_status: str
    page_count: Optional[int]
    uploaded_at: datetime
    error_message: Optional[str]

    class Config:
        from_attributes = True


# ─── Project Update Schemas ───────────────────────────────────────────────────

class ProjectUpdateCreate(BaseModel):
    project_id: int
    source_id: int
    reporting_week: Optional[str] = None
    event_date: Optional[str] = None
    event_type: str
    category: Optional[str] = None
    description: str
    metric_name: Optional[str] = None
    previous_value: Optional[str] = None
    current_value: Optional[str] = None
    impact: Optional[str] = None
    severity: Optional[str] = None
    evidence_filename: Optional[str] = None
    evidence_page: Optional[int] = None


class ProjectUpdateResponse(BaseModel):
    id: int
    project_id: int
    source_id: int
    reporting_week: Optional[str]
    event_date: Optional[str]
    event_type: str
    category: Optional[str]
    description: str
    metric_name: Optional[str]
    previous_value: Optional[str]
    current_value: Optional[str]
    impact: Optional[str]
    severity: Optional[str]
    evidence_filename: Optional[str]
    evidence_page: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Extracted Update (LLM Output) ────────────────────────────────────────────

class ExtractedUpdate(BaseModel):
    """Validated LLM-extracted project update."""
    event_type: str
    category: Optional[str] = None
    description: str
    reporting_week: Optional[str] = None
    event_date: Optional[str] = None
    metric_name: Optional[str] = None
    previous_value: Optional[str] = None
    current_value: Optional[str] = None
    impact: Optional[str] = None
    severity: Optional[str] = None
    evidence: Optional[Dict[str, Any]] = None

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, v):
        if v and v.lower() not in {"low", "medium", "high"}:
            return "medium"
        return v.lower() if v else None


class ExtractionResult(BaseModel):
    reporting_week: Optional[str] = None
    updates: List[ExtractedUpdate] = []


# ─── Digest Schemas ───────────────────────────────────────────────────────────

class WeeklyDigestCreate(BaseModel):
    project_id: int
    week_start: str
    week_end: str
    reporting_week: Optional[str] = None
    executive_summary: Optional[str] = None
    digest_content: Optional[Dict[str, Any]] = None
    status: str = "generating"
    version: int = 1


class DigestSourceCreate(BaseModel):
    digest_id: int
    source_id: Optional[int] = None
    evidence_reference: Optional[str] = None


class DigestResponse(BaseModel):
    id: int
    project_id: int
    week_start: str
    week_end: str
    reporting_week: Optional[str]
    executive_summary: Optional[str]
    digest_content: Optional[Dict[str, Any]]
    status: str
    version: int
    created_at: datetime

    class Config:
        from_attributes = True


class DigestGenerateRequest(BaseModel):
    week_start: str  # YYYY-MM-DD
    week_end: str    # YYYY-MM-DD
    reporting_week: Optional[str] = None  # e.g. 2026-W47
    document_ids: Optional[List[int]] = None  # optional filter
    force_regenerate: bool = False


class DigestCompareRequest(BaseModel):
    digest_id_a: int
    digest_id_b: int


# ─── Dashboard ────────────────────────────────────────────────────────────────

class DashboardStats(BaseModel):
    total_projects: int
    documents_processed: int
    weekly_digests_generated: int
    high_risk_items: int
