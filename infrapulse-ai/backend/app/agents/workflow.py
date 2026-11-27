"""
LangGraph workflow definition for the InfraPulse AI multi-agent pipeline.

Graph: START → Update Extraction → Change Detection → Risk & Impact ─┐
                                                              Verification ─┤
                                                                    └─→ Synthesis → END
"""
import logging
from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.update_extraction import update_extraction_node
from app.agents.change_detection import change_detection_node
from app.agents.risk_impact import risk_impact_node
from app.agents.verification import verification_node
from app.agents.synthesis import synthesis_node

logger = logging.getLogger(__name__)


def build_workflow():
    """Construct and compile the LangGraph agent workflow."""
    graph = StateGraph(AgentState)

    # Register nodes
    graph.add_node("update_extraction", update_extraction_node)
    graph.add_node("change_detection", change_detection_node)
    graph.add_node("risk_impact", risk_impact_node)
    graph.add_node("verification", verification_node)
    graph.add_node("synthesis", synthesis_node)

    # Define edges (sequential pipeline)
    graph.set_entry_point("update_extraction")
    graph.add_edge("update_extraction", "change_detection")
    graph.add_edge("change_detection", "risk_impact")
    graph.add_edge("risk_impact", "verification")
    graph.add_edge("verification", "synthesis")
    graph.add_edge("synthesis", END)

    return graph.compile()


# Singleton workflow instance
_workflow = None


def get_workflow():
    global _workflow
    if _workflow is None:
        _workflow = build_workflow()
    return _workflow


def run_digest_workflow(
    project_id: int,
    project_name: str,
    project_location: str,
    reporting_period: str,
    week_start: str,
    week_end: str,
    current_documents: list,
    document_text_map: dict,
    historical_updates: list,
) -> dict:
    """
    Execute the full digest generation workflow.
    Returns the final AgentState dict.
    """
    workflow = get_workflow()

    initial_state: AgentState = {
        "project_id": project_id,
        "project_name": project_name,
        "project_location": project_location,
        "reporting_period": reporting_period,
        "week_start": week_start,
        "week_end": week_end,
        "current_documents": current_documents,
        "historical_updates": historical_updates,
        "document_text_map": document_text_map,
        "extracted_facts": [],
        "detected_changes": [],
        "identified_risks": [],
        "verification_findings": [],
        "evidence_references": [],
        "final_digest": None,
        "processing_errors": [],
    }

    logger.info(f"Starting digest workflow for project {project_id}, period {reporting_period}")
    result = workflow.invoke(initial_state)
    logger.info(f"Workflow completed. Errors: {result.get('processing_errors', [])}")
    return result
