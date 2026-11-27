# InfraPulse AI — Automated Infrastructure Intelligence & Weekly Executive Digest Platform

InfraPulse AI is an end-to-end infrastructure intelligence platform that ingests multi-source project documents (progress reports, contractor updates, financial statements, meeting minutes, environmental/risk reports), extracts structured project updates, performs **temporal comparison** across reporting weeks, detects cross-document inconsistencies, and generates evidence-backed weekly executive digests using a deterministic **LangGraph** multi-agent workflow powered by **Groq** and **ChromaDB**.

---

## Core Capabilities

- **Project & Document Management**: Create and manage infrastructure projects with budgets, locations, and target completion dates. Upload PDF, DOCX, and XLSX documents with automatic or manual reporting week tagging (`YYYY-Www`).
- **Structured Ingestion & Vector Retrieval**: Extracts text with page/paragraph markers (`PyMuPDF`, `python-docx`, `openpyxl`), chunks into overlapping windows, generates local embeddings via `sentence-transformers` (`all-MiniLM-L6-v2`), stores in project-isolated **ChromaDB** collections, and extracts structured `ProjectUpdate` records into **SQLite**.
- **5-Agent LangGraph Workflow**:
  1. **Update Extraction Agent**: Extracts structured facts, metrics, milestones, risks, and decisions with source/page citations.
  2. **Change Detection Agent**: Compares current-week facts against historical `ProjectUpdate` records; computes numerical differences in Python (not the LLM) to distinguish percentage points from percentage change.
  3. **Risk & Impact Agent**: Categorizes and scores risks (`low` / `medium` / `high`) and tracks status (`new`, `ongoing`, `escalated`, `reduced`, `resolved`).
  4. **Verification Agent**: Cross-checks multiple documents in the same reporting period to flag direct contradictions or inconsistencies while preserving both source references.
  5. **Executive Synthesis Agent**: Produces a structured, decision-oriented executive digest.
- **Temporal Digest Comparison & PDF Export**: Compare any two historical digests side-by-side and export any completed digest as a formatted executive PDF via **ReportLab**.

---

## Architecture

```
React Frontend (Vite + Tailwind + Recharts)
        │
        ▼
FastAPI Backend
  ├── Project & Document APIs (SQLAlchemy + SQLite)
  ├── Ingestion Pipeline (PyMuPDF / python-docx / openpyxl → Chunker → SentenceTransformers → ChromaDB)
  ├── LangGraph Multi-Agent Workflow (Groq LLM)
  │     Update Extraction → Change Detection → Risk & Impact → Verification → Executive Synthesis
  └── Report Service (ReportLab PDF Export)
```

---

## Setup & Running Locally

### 1. Backend Setup

```bash
cd infrapulse-ai/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and set your Groq API key and a currently supported Groq model ID:
```env
GROQ_API_KEY=gsk_your_actual_key_here
GROQ_MODEL=openai/gpt-oss-120b
DATABASE_URL=sqlite:///./infrapulse.db
CHROMA_PATH=./storage/chroma
UPLOAD_DIR=./storage/uploads
FRONTEND_URL=http://localhost:5173
```

Start the FastAPI server:
```bash
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd infrapulse-ai/frontend
cp .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Loading Sample Demonstration Data

> **Disclaimer**: All sample data for **NH-XYZ Highway Expansion** is fictional demonstration data.

1. Generate the sample PDFs:
   ```bash
   cd infrapulse-ai/sample_documents
   python generate_samples.py
   ```
2. In the UI, go to **Projects** and create a project named `NH-XYZ Highway Expansion` (Location: `Northern Corridor`, Budget: `48500000`).
3. Go to **Sources**, select the project, set Reporting Week to `2026-W46`, and upload the `week46_*.pdf` files. Wait for status to become `processed`.
4. Go to **Weekly Digests**, select `2026-W46` (`2026-11-10` to `2026-11-16`), and click **Generate Digest**.
5. Return to **Sources**, set Reporting Week to `2026-W47`, and upload the `week47_*.pdf` files.
6. Return to **Weekly Digests**, select `2026-W47` (`2026-11-17` to `2026-11-23`), and click **Generate Digest**.
   - The digest will detect the **+7 percentage-point** progress increase (54% → 61%), the **new cement supply risk**, the **escalated ECC delay**, and the **61% vs 63% cross-document inconsistency** in `week47_contractor_update.pdf`.
7. Go to **Compare** to view `2026-W46` vs `2026-W47` side-by-side, or click **Download PDF** in **Weekly Digests**.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/projects` | Create a project |
| `GET` | `/api/projects` | List all projects |
| `GET` | `/api/projects/{project_id}` | Get project details |
| `PUT` | `/api/projects/{project_id}` | Update project |
| `DELETE` | `/api/projects/{project_id}` | Delete project (cascades all records) |
| `GET` | `/api/dashboard/stats` | Get dashboard summary counts |
| `POST` | `/api/projects/{project_id}/documents` | Upload & ingest document (PDF/DOCX/XLSX) |
| `GET` | `/api/projects/{project_id}/documents` | List project documents |
| `GET` | `/api/documents/{document_id}` | Get document status & metadata |
| `DELETE` | `/api/documents/{document_id}` | Delete document, chunks, and updates |
| `GET` | `/api/projects/{project_id}/updates` | List structured updates (filterable by week) |
| `GET` | `/api/projects/{project_id}/changes` | Get current vs historical updates |
| `POST` | `/api/projects/{project_id}/digests/generate` | Run LangGraph workflow & save digest |
| `GET` | `/api/projects/{project_id}/digests` | List project digests |
| `GET` | `/api/projects/{project_id}/digests/{digest_id}` | Get specific digest |
| `POST` | `/api/projects/{project_id}/digests/compare` | Compare two digests |
| `GET` | `/api/digests/{digest_id}/download` | Download formatted PDF digest |

---

## Technical Architecture Summary (Interview Ready)

InfraPulse AI solves the temporal intelligence gap in infrastructure reporting by separating **extraction** from **period-over-period synthesis**:
- During ingestion, documents are parsed with page/paragraph provenance, embedded into project-isolated ChromaDB collections for evidence retrieval, and distilled into typed `ProjectUpdate` rows in SQLite.
- When generating a weekly digest, a deterministic 5-node **LangGraph** state machine processes current-week documents alongside historical structured updates. Numerical deltas are computed deterministically in Python (`change_detection.py`), cross-document conflicts are surfaced without assuming recency equals truth (`verification.py`), and the final executive digest cites exact filenames and page numbers.
