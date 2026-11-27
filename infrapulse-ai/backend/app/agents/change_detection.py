"""Change Detection Agent: identifies changes vs. historical data."""
import json
import logging
import re
from typing import Any, Dict
from app.agents.state import AgentState
from app.agents.prompts import CHANGE_DETECTION_PROMPT
from app.agents.update_extraction import parse_llm_json
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


def calculate_numerical_diff(current: str, previous: str) -> str | None:
    """Calculate numerical difference in Python (not LLM)."""
    if not current or not previous:
        return None
    try:
        cur_num = float(re.sub(r"[^0-9.\-]", "", str(current)))
        prev_num = float(re.sub(r"[^0-9.\-]", "", str(previous)))
        diff = cur_num - prev_num
        # Format nicely
        if diff == int(diff):
            return f"{'+' if diff >= 0 else ''}{int(diff)}"
        return f"{'+' if diff >= 0 else ''}{diff:.2f}"
    except (ValueError, TypeError):
        return None


def change_detection_node(state: AgentState) -> Dict[str, Any]:
    """Compare current facts against historical updates."""
    llm = get_llm(temperature=0.05)
    errors = list(state.get("processing_errors", []))

    current_facts = state.get("extracted_facts", [])
    historical_updates = state.get("historical_updates", [])

    if not current_facts:
        return {
            "detected_changes": [],
            "processing_errors": errors + ["No current facts to compare."],
        }

    # Serialize facts for prompt (limit size)
    current_facts_str = json.dumps(current_facts[:30], indent=2)
    historical_str = json.dumps(historical_updates[:40], indent=2) if historical_updates else "No historical data available. This is a baseline period."

    prompt = CHANGE_DETECTION_PROMPT.format(
        project_name=state["project_name"],
        reporting_period=state["reporting_period"],
        current_facts=current_facts_str[:6000],
        historical_data=historical_str[:6000],
    )

    try:
        response = llm.invoke(prompt)
        result = parse_llm_json(response.content)
        changes = result.get("changes", [])

        # Calculate numerical differences in Python for any change with numeric values
        for change in changes:
            if change.get("current_value") and change.get("previous_value"):
                py_diff = calculate_numerical_diff(
                    change.get("current_value", ""),
                    change.get("previous_value", ""),
                )
                if py_diff:
                    change["python_calculated_difference"] = py_diff
                    # Override LLM's diff with Python-calculated one
                    change["numerical_difference"] = py_diff

        return {
            "detected_changes": changes,
            "processing_errors": errors,
        }

    except Exception as e:
        err_msg = f"Change detection failed: {str(e)}"
        logger.error(err_msg)
        return {
            "detected_changes": [],
            "processing_errors": errors + [err_msg],
        }
