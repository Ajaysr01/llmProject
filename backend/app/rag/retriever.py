"""RAG retriever: semantic search interface for agents."""
from typing import List, Dict, Any, Optional
from app.rag.vector_store import search_project_documents


def retrieve_evidence(
    query: str,
    project_id: int,
    n_results: int = 6,
    reporting_week: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Retrieve relevant document chunks for a query within a project."""
    return search_project_documents(
        query=query,
        project_id=project_id,
        n_results=n_results,
        reporting_week=reporting_week,
    )


def format_evidence_for_prompt(hits: List[Dict[str, Any]]) -> str:
    """Format retrieved chunks into a prompt-friendly string."""
    if not hits:
        return "No supporting evidence retrieved."
    parts = []
    for i, hit in enumerate(hits):
        meta = hit.get("metadata", {})
        filename = meta.get("filename", "unknown")
        page = meta.get("page_number", "?")
        parts.append(f"[Source {i+1}: {filename}, page {page}]\n{hit['text']}")
    return "\n\n---\n\n".join(parts)
