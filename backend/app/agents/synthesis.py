"""Executive Synthesis Agent: generates the final weekly digest."""
import json
import logging
from typing import Any, Dict
from app.agents.state import AgentState
from app.agents.prompts import SYNTHESIS_PROMPT
from app.agents.update_extraction import parse_llm_json
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


def synthesis_node(state: AgentState) -> Dict[str, Any]:
    """Produce the final structured executive digest."""
    llm = get_llm(temperature=0.1)
    errors = list(state.get("processing_errors", []))

    if not state.get("extracted_facts"):
        return {
            "final_digest": None,
            "processing_errors": errors + ["Cannot generate digest: no extracted facts available."],
        }

    # Build project location from state if available
    project_location = state.get("project_location", "Not specified")

    prompt = SYNTHESIS_PROMPT.format(
        project_name=state["project_name"],
        project_location=project_location,
        reporting_period=state["reporting_period"],
        week_start=state["week_start"],
        week_end=state["week_end"],
        extracted_facts=json.dumps(state.get("extracted_facts", [])[:30], indent=2)[:5000],
        detected_changes=json.dumps(state.get("detected_changes", [])[:20], indent=2)[:3000],
        identified_risks=json.dumps(state.get("identified_risks", [])[:15], indent=2)[:3000],
        verification_findings=json.dumps(state.get("verification_findings", [])[:10], indent=2)[:2000],
    )

    try:
        response = llm.invoke(prompt)
        digest = parse_llm_json(response.content)

        # Attach error log to digest if any
        if errors:
            digest["processing_warnings"] = errors

        logger.info("Executive digest generated successfully.")
        return {
            "final_digest": digest,
            "processing_errors": errors,
        }

    except Exception as e:
        err_msg = f"Synthesis failed: {str(e)}"
        logger.error(err_msg)
        return {
            "final_digest": None,
            "processing_errors": errors + [err_msg],
        }
