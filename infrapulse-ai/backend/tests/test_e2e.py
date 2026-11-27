"""End-to-end verification tests for InfraPulse AI backend."""
import io
import json
import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Ensure backend is on path and use isolated test DB
BACKEND_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BACKEND_DIR))

os.environ["DATABASE_URL"] = "sqlite:///./test_infrapulse.db"
os.environ["CHROMA_PATH"] = "./storage/test_chroma"
os.environ["UPLOAD_DIR"] = "./storage/test_uploads"
os.environ["GROQ_API_KEY"] = "test-key-for-mocked-tests"

from fastapi.testclient import TestClient
from app.main import app
from app.database.database import Base, engine
from app.agents.change_detection import calculate_numerical_diff
from app.agents.workflow import build_workflow
from app.ingestion.extractor import extract_text, guess_reporting_week
from app.ingestion.chunker import chunk_text
from app.services.report_service import generate_digest_pdf


def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_numerical_diff():
    assert calculate_numerical_diff("61%", "54%") == "+7"
    assert calculate_numerical_diff("49,200,000", "48,500,000") == "+700000"
    assert calculate_numerical_diff("50", "55") == "-5"
    assert calculate_numerical_diff(None, "50") is None
    print("✓ test_numerical_diff passed")


def test_chunker_and_extractor():
    sample_pdf = BACKEND_DIR.parent / "sample_documents" / "week47_progress_report.pdf"
    assert sample_pdf.exists(), f"Sample PDF not found at {sample_pdf}"
    text, page_count = extract_text(str(sample_pdf), "pdf")
    assert page_count >= 1
    assert "61%" in text
    assert "[PAGE 1]" in text
    week = guess_reporting_week(text)
    assert week == "2026-W47", f"Expected 2026-W47, got {week}"

    chunks = chunk_text(text, chunk_size=120, overlap=20, metadata={"filename": "week47_progress_report.pdf"})
    assert len(chunks) >= 1
    assert chunks[0]["page_number"] == 1
    print(f"✓ test_chunker_and_extractor passed ({page_count} pages, {len(chunks)} chunks, week={week})")


def test_pdf_generation():
    sample_digest = {
        "executive_summary": "Project progressed from 54% to 61% (+7 percentage points). Cement supply disruption is a critical new risk.",
        "overall_project_status": {
            "status": "At Risk",
            "current_completion_percentage": 61,
            "previous_completion_percentage": 54,
            "progress_this_week": "+7 percentage points",
            "key_concern": "Cement supply suspension by Himalaya Cement Ltd.",
        },
        "key_developments": [
            {"title": "Carriageway Progress", "description": "Reached 70% completion.", "source": "week47_progress_report.pdf, page 1"}
        ],
        "progress_and_milestones": [
            {"milestone": "M-02 Bridge Deck", "status": "delayed", "detail": "Pushed 21 days to Feb 5, 2027.", "source": "week47_progress_report.pdf, page 1"}
        ],
        "budget_and_schedule": {
            "budget_status": "Over Budget",
            "schedule_status": "Delayed",
            "details": ["Projected overrun of USD 700,000 (1.44%)."],
            "sources": ["week47_financial_report.pdf, page 1"],
        },
        "new_and_escalating_risks": [
            {"risk": "Cement supply disruption (8 days stock)", "severity": "high", "status": "new", "impact": "Concrete works halt Dec 1", "source": "week47_material_delay_notification.pdf, page 1"}
        ],
        "unresolved_issues": [
            {"issue": "Environmental Clearance Certificate pending", "weeks_unresolved": 2, "last_status": "REA requested soil study", "source": "week47_environmental_report.pdf, page 1"}
        ],
        "cross_document_inconsistencies": [
            {"topic": "Overall Completion %", "finding": "Official 61% vs internal contractor tracking 63%", "sources": ["week47_progress_report.pdf", "week47_contractor_update.pdf"]}
        ],
        "decisions_required": [
            {"decision": "Approve Eastern Cements at 12% premium", "urgency": "immediate", "context": "Avoid Dec 1 concrete stoppage"}
        ],
        "recommended_actions": [
            {"action": "Approve VO-07 for USD 85,000", "responsible": "Project Director", "timeline": "By Nov 27, 2026"}
        ],
        "supporting_sources": [
            {"filename": "week47_progress_report.pdf", "type": "Progress Report", "reporting_period": "2026-W47", "key_contributions": "Overall progress and milestones"}
        ],
        "data_limitations": None,
    }
    pdf_bytes = generate_digest_pdf(
        project_name="NH-XYZ Highway Expansion",
        project_location="Northern Corridor",
        reporting_period="2026-W47",
        week_start="2026-11-17",
        week_end="2026-11-23",
        digest_content=sample_digest,
    )
    assert pdf_bytes[:4] == b"%PDF"
    assert len(pdf_bytes) > 2000
    print(f"✓ test_pdf_generation passed ({len(pdf_bytes)} bytes)")


def test_workflow_compiles():
    wf = build_workflow()
    assert wf is not None
    print("✓ test_workflow_compiles passed")


def test_api_e2e():
    setup_db()
    with TestClient(app) as client:
        # Health
        r = client.get("/health")
        assert r.status_code == 200 and r.json()["status"] == "healthy"

        # Create project
        r = client.post("/api/projects", json={
            "name": "NH-XYZ Highway Expansion",
            "location": "Northern Corridor",
            "description": "Fictional demonstration highway project",
            "budget": 48500000,
        })
        assert r.status_code == 201
        project_id = r.json()["id"]

        # List & Update project
        assert len(client.get("/api/projects").json()) == 1
        r = client.put(f"/api/projects/{project_id}", json={"location": "Northern Corridor (Updated)"})
        assert r.status_code == 200 and "Updated" in r.json()["location"]

        # Dashboard stats
        stats = client.get("/api/dashboard/stats").json()
        assert stats["total_projects"] == 1

        # Reject invalid file type & empty file
        r = client.post(
            f"/api/projects/{project_id}/documents",
            files={"file": ("bad.exe", b"binary", "application/octet-stream")},
        )
        assert r.status_code == 400
        r = client.post(
            f"/api/projects/{project_id}/documents",
            files={"file": ("empty.pdf", b"", "application/pdf")},
        )
        assert r.status_code == 400

        # Mock LLM & embeddings for deterministic E2E upload + digest generation
        mock_extraction = json.dumps({
            "reporting_week": "2026-W47",
            "updates": [{
                "event_type": "progress_update",
                "category": "construction",
                "description": "Overall completion reached 61%, up from 54%.",
                "reporting_week": "2026-W47",
                "event_date": "2026-11-23",
                "metric_name": "project_completion_percentage",
                "previous_value": "54%",
                "current_value": "61%",
                "impact": None,
                "severity": "low",
                "evidence": {"filename": "week47_progress_report.pdf", "page": 1},
            }],
        })
        mock_changes = json.dumps({
            "has_historical_data": False,
            "changes": [{
                "change_type": "progress_increase",
                "description": "Project completion increased from 54% to 61%",
                "current_value": "61%",
                "previous_value": "54%",
                "numerical_difference": "+7",
                "significance": "high",
                "current_source": "week47_progress_report.pdf (2026-W47)",
                "historical_source": None,
            }],
            "summary": "Progress increased by 7 percentage points.",
        })
        mock_risks = json.dumps({
            "risks": [{
                "risk_id": "R-003",
                "category": "supply_chain",
                "severity": "high",
                "status": "new",
                "description": "Cement supply suspension",
                "potential_impact": "Concrete works halt Dec 1",
                "evidence": {"filename": "week47_progress_report.pdf", "page": 1, "quote": "8 days of supply"},
                "mitigation": "Approve Eastern Cements",
            }],
            "risk_summary": "High supply chain risk.",
        })
        mock_synthesis = json.dumps({
            "executive_summary": "NH-XYZ Highway Expansion reached 61% completion (+7 pp).",
            "overall_project_status": {
                "status": "At Risk",
                "current_completion_percentage": 61,
                "previous_completion_percentage": 54,
                "progress_this_week": "+7 percentage points",
                "key_concern": "Cement supply disruption",
            },
            "key_developments": [{"title": "Progress", "description": "Reached 61%", "source": "week47_progress_report.pdf, page 1"}],
            "progress_and_milestones": [],
            "budget_and_schedule": {"budget_status": "Over Budget", "schedule_status": "Delayed", "details": [], "sources": []},
            "new_and_escalating_risks": [{"risk": "Cement supply", "severity": "high", "status": "new", "impact": "Work halt", "source": "week47_progress_report.pdf, page 1"}],
            "unresolved_issues": [],
            "cross_document_inconsistencies": [],
            "decisions_required": [{"decision": "Approve Eastern Cements", "urgency": "immediate", "context": "8 days stock"}],
            "recommended_actions": [],
            "supporting_sources": [{"filename": "week47_progress_report.pdf", "type": "PDF", "reporting_period": "2026-W47", "key_contributions": "Progress & risks"}],
            "data_limitations": None,
        })

        mock_llm = MagicMock()
        mock_llm.invoke.side_effect = [
            MagicMock(content=mock_extraction),   # ingestion
            MagicMock(content=mock_extraction),   # workflow update_extraction
            MagicMock(content=mock_changes),      # workflow change_detection
            MagicMock(content=mock_risks),        # workflow risk_impact
            MagicMock(content=mock_synthesis),    # workflow synthesis (verification skipped for single doc)
        ]

        sample_pdf = BACKEND_DIR.parent / "sample_documents" / "week47_progress_report.pdf"
        with patch("app.ingestion.processor.get_llm", return_value=mock_llm), \
             patch("app.agents.update_extraction.get_llm", return_value=mock_llm), \
             patch("app.agents.change_detection.get_llm", return_value=mock_llm), \
             patch("app.agents.risk_impact.get_llm", return_value=mock_llm), \
             patch("app.agents.synthesis.get_llm", return_value=mock_llm), \
             patch("app.rag.vector_store.embed_texts", side_effect=lambda texts: [[0.1] * 384 for _ in texts]):

            with open(sample_pdf, "rb") as f:
                r = client.post(
                    f"/api/projects/{project_id}/documents",
                    files={"file": ("week47_progress_report.pdf", f, "application/pdf")},
                    data={"reporting_week": "2026-W47"},
                )
            assert r.status_code == 201
            doc_id = r.json()["id"]

            # Check document processed and updates saved
            doc = client.get(f"/api/documents/{doc_id}").json()
            assert doc["processing_status"] == "processed", f"Expected processed, got {doc}"
            updates = client.get(f"/api/projects/{project_id}/updates").json()
            assert len(updates) == 1

            # Generate digest
            r = client.post(f"/api/projects/{project_id}/digests/generate", json={
                "week_start": "2026-11-17",
                "week_end": "2026-11-23",
                "reporting_week": "2026-W47",
            })
            assert r.status_code == 200, r.text
            digest_id = r.json()["id"]
            assert r.json()["status"] == "completed"

            # Download PDF
            pdf_res = client.get(f"/api/digests/{digest_id}/download")
            assert pdf_res.status_code == 200
            assert pdf_res.headers["content-type"] == "application/pdf"
            assert pdf_res.content[:4] == b"%PDF"

        # Delete project (cascades everything)
        r = client.delete(f"/api/projects/{project_id}")
        assert r.status_code == 204
        assert client.get(f"/api/projects/{project_id}").status_code == 404
        print("✓ test_api_e2e passed")


if __name__ == "__main__":
    test_numerical_diff()
    test_chunker_and_extractor()
    test_pdf_generation()
    test_workflow_compiles()
    test_api_e2e()
    # Cleanup test artifacts
    for p in ["test_infrapulse.db", "test_infrapulse.db-wal", "test_infrapulse.db-shm"]:
        if os.path.exists(p):
            os.remove(p)
    print("\nALL TESTS PASSED!")
