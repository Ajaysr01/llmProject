"""LangGraph agent state definition."""
from typing import Any, Dict, List, Optional, TypedDict


class AgentState(TypedDict):
    """Shared state passed between all agents in the LangGraph workflow."""
    # Context
    project_id: int
    project_name: str
    reporting_period: str           # e.g. "2026-W47"
    week_start: str                 # YYYY-MM-DD
    week_end: str                   # YYYY-MM-DD

    # Data inputs
    current_documents: List[Dict[str, Any]]     # Document records for current week
    historical_updates: List[Dict[str, Any]]     # Previous weeks' ProjectUpdate records
    document_text_map: Dict[int, str]            # {doc_id: extracted_text}

    # Agent outputs
    extracted_facts: List[Dict[str, Any]]        # From Update Extraction Agent
    detected_changes: List[Dict[str, Any]]       # From Change Detection Agent
    identified_risks: List[Dict[str, Any]]       # From Risk & Impact Agent
    verification_findings: List[Dict[str, Any]]  # From Verification Agent
    evidence_references: List[Dict[str, Any]]    # Collected evidence refs

    # Final output
    final_digest: Optional[Dict[str, Any]]

    # Error tracking
    processing_errors: List[str]
