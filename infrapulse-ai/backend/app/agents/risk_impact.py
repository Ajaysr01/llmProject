"""Risk & Impact Agent: identifies and assesses project risks."""
import json
import logging
from typing import Any, Dict
from app.agents.state import AgentState
from app.agents.prompts import RISK_IMPACT_PROMPT
from app.agents.update_extraction import parse_llm_json
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


def risk_impact_node(state: AgentState) -> Dict[str, Any]:
    """Identify and assess risks from current facts and detected changes."""
    llm = get_llm(temperature=0.05)
    errors = list(state.get("processing_errors", []))

    current_facts = state.get("extracted_facts", [])
    detected_changes = state.get("detected_changes", [])

    if not current_facts and not detected_changes:
        return {
            "identified_risks": [],
            "processing_errors": errors + ["No data for risk analysis."],
        }

    prompt = RISK_IMPACT_PROMPT.format(
        project_name=state["project_name"],
        reporting_period=state["reporting_period"],
        current_facts=json.dumps(current_facts[:30], indent=2)[:5000],
        detected_changes=json.dumps(detected_changes[:20], indent=2)[:3000],
    )

    try:
        response = llm.invoke(prompt)
        result = parse_llm_json(response.content)
        risks = result.get("risks", [])
        logger.info(f"Identified {len(risks)} risks")
        return {
            "identified_risks": risks,
            "processing_errors": errors,
        }

    except Exception as e:
        err_msg = f"Risk analysis failed: {str(e)}"
        logger.error(err_msg)
        return {
            "identified_risks": [],
            "processing_errors": errors + [err_msg],
        }
