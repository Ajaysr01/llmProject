"""Update Extraction Agent: extracts structured facts from document text."""
import json
import logging
from typing import Any, Dict
from app.agents.state import AgentState
from app.agents.prompts import UPDATE_EXTRACTION_PROMPT
from app.core.llm import get_llm

logger = logging.getLogger(__name__)


def parse_llm_json(text: str) -> dict:
    """Robustly extract JSON from LLM response, with truncation recovery."""
    import re

    text = text.strip()
    # Strip markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence_match:
        text = fence_match.group(1).strip()

    # Try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Try extracting outer JSON object
    match = re.search(r"\{[\s\S]*\}", text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass

    # Truncated JSON recovery: find the last complete object inside the primary array
    start = text.find("{")
    if start != -1:
        candidate = text[start:]
        # Walk backwards from each '}' to find the last valid object boundary before truncation
        for pos in range(len(candidate) - 1, 0, -1):
            if candidate[pos] == "}":
                for suffix in ("]}", "}"):
                    try:
                        return json.loads(candidate[: pos + 1] + suffix)
                    except json.JSONDecodeError:
                        continue

    raise ValueError(f"Could not parse JSON from LLM response: {text[:200]}")


def update_extraction_node(state: AgentState) -> Dict[str, Any]:
    """
    Extract structured facts from all current-week documents.
    Returns updated state with 'extracted_facts' and 'evidence_references'.
    """
    llm = get_llm(temperature=0.05)
    all_facts = []
    evidence_refs = list(state.get("evidence_references", []))
    errors = list(state.get("processing_errors", []))

    for doc in state.get("current_documents", []):
        doc_id = doc["id"]
        filename = doc["filename"]
        doc_text = state.get("document_text_map", {}).get(doc_id, "")

        if not doc_text:
            logger.warning(f"No text found for document {doc_id}: {filename}")
            continue

        # Truncate text to avoid token limit issues
        truncated_text = doc_text[:12000]

        prompt = UPDATE_EXTRACTION_PROMPT.format(
            project_name=state["project_name"],
            reporting_period=state["reporting_period"],
            filename=filename,
            document_text=truncated_text,
        )

        try:
            response = llm.invoke(prompt)
            result = parse_llm_json(response.content)

            updates = result.get("updates", [])
            for u in updates:
                u["source_doc_id"] = doc_id
                u["source_filename"] = filename
                # Ensure evidence has filename
                if u.get("evidence") is None:
                    u["evidence"] = {"filename": filename, "page": None}
                elif "filename" not in u.get("evidence", {}):
                    u["evidence"]["filename"] = filename
                all_facts.append(u)

                # Collect evidence refs
                evidence_refs.append({
                    "document_id": doc_id,
                    "filename": filename,
                    "page": u.get("evidence", {}).get("page"),
                    "event_type": u.get("event_type"),
                })

            logger.info(f"Extracted {len(updates)} facts from {filename}")

        except Exception as e:
            err_msg = f"Update extraction failed for {filename}: {str(e)}"
            logger.error(err_msg)
            errors.append(err_msg)

    return {
        "extracted_facts": all_facts,
        "evidence_references": evidence_refs,
        "processing_errors": errors,
    }
