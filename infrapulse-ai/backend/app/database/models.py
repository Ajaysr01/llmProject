from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column, Integer, String, Text, Float, DateTime, ForeignKey,
    Boolean, JSON, Index
)
from sqlalchemy.orm import relationship
from app.database.database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    location = Column(String(255))
    description = Column(Text)
    budget = Column(Float, nullable=True)
    planned_completion = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    documents = relationship("Document", back_populates="project", cascade="all, delete-orphan")
    updates = relationship("ProjectUpdate", back_populates="project", cascade="all, delete-orphan")
    digests = relationship("WeeklyDigest", back_populates="project", cascade="all, delete-orphan")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    filename = Column(String(512), nullable=False)
    file_path = Column(String(1024), nullable=False)
    file_type = Column(String(20), nullable=False)  # pdf, docx, xlsx
    reporting_week = Column(String(10), nullable=True)   # ISO week: 2026-W47
    reporting_start = Column(DateTime, nullable=True)
    reporting_end = Column(DateTime, nullable=True)
    extracted_text = Column(Text, nullable=True)
    processing_status = Column(String(20), default="uploaded")  # uploaded, processing, processed, failed
    error_message = Column(Text, nullable=True)
    page_count = Column(Integer, nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="documents")
    updates = relationship("ProjectUpdate", back_populates="source_document", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_documents_project_reporting", "project_id", "reporting_week"),
    )


class ProjectUpdate(Base):
    __tablename__ = "project_updates"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    source_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    reporting_week = Column(String(10), nullable=True, index=True)  # ISO week: 2026-W47
    event_date = Column(String(20), nullable=True)
    event_type = Column(String(50), nullable=False)
    category = Column(String(50), nullable=True)
    description = Column(Text, nullable=False)
    metric_name = Column(String(100), nullable=True)
    previous_value = Column(String(100), nullable=True)
    current_value = Column(String(100), nullable=True)
    impact = Column(Text, nullable=True)
    severity = Column(String(20), nullable=True)  # low, medium, high
    evidence_filename = Column(String(512), nullable=True)
    evidence_page = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="updates")
    source_document = relationship("Document", back_populates="updates")

    __table_args__ = (
        Index("ix_updates_project_week", "project_id", "reporting_week"),
    )


class WeeklyDigest(Base):
    __tablename__ = "weekly_digests"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    week_start = Column(String(20), nullable=False)
    week_end = Column(String(20), nullable=False)
    reporting_week = Column(String(10), nullable=True, index=True)
    executive_summary = Column(Text, nullable=True)
    digest_content = Column(JSON, nullable=True)  # Full structured digest
    status = Column(String(20), default="generating")  # generating, completed, failed
    version = Column(Integer, default=1)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    project = relationship("Project", back_populates="digests")
    sources = relationship("DigestSource", back_populates="digest", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_digests_project_week", "project_id", "reporting_week"),
    )


class DigestSource(Base):
    __tablename__ = "digest_sources"

    id = Column(Integer, primary_key=True, index=True)
    digest_id = Column(Integer, ForeignKey("weekly_digests.id", ondelete="CASCADE"), nullable=False, index=True)
    source_id = Column(Integer, ForeignKey("documents.id", ondelete="SET NULL"), nullable=True)
    evidence_reference = Column(Text, nullable=True)

    # Relationships
    digest = relationship("WeeklyDigest", back_populates="sources")
