"""Verification Agent: identifies cross-document inconsistencies."""
import json
import logging
from typing import Any, Dict
from app.agents.state import AgentState
from app.agents.prompts import VERIFICATION_PROMPT
from app.agents.update_extraction import parse_llm_json
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


def verification_node(state: AgentState) -> Dict[str, Any]:
    """Check for inconsistencies across current-week documents."""
    llm = get_llm(temperature=0.05)
    errors = list(state.get("processing_errors", []))

    current_facts = state.get("extracted_facts", [])

    if not current_facts:
        return {
            "verification_findings": [],
            "processing_errors": errors,
        }

    # Only run verification if we have more than one document
    doc_ids = {f.get("source_doc_id") for f in current_facts}
    if len(doc_ids) < 2:
        return {
            "verification_findings": [{
                "finding_type": "insufficient_information",
                "topic": "Single Document",
                "description": "Only one document available; cross-document verification not applicable.",
                "source_a": None,
                "source_b": None,
                "likely_explanation": "Upload multiple documents to enable cross-document verification.",
            }],
            "processing_errors": errors,
        }

    prompt = VERIFICATION_PROMPT.format(
        project_name=state["project_name"],
        reporting_period=state["reporting_period"],
        all_current_facts=json.dumps(current_facts[:40], indent=2)[:7000],
    )

    try:
        response = llm.invoke(prompt)
        result = parse_llm_json(response.content)
        findings = result.get("findings", [])
        logger.info(f"Found {len(findings)} verification findings")
        return {
            "verification_findings": findings,
            "processing_errors": errors,
        }

    except Exception as e:
        err_msg = f"Verification failed: {str(e)}"
        logger.error(err_msg)
        return {
            "verification_findings": [],
            "processing_errors": errors + [err_msg],
        }
