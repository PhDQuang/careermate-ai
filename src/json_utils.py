import json
import re
from typing import Any, Dict


def extract_json_from_text(text: str) -> Dict[str, Any]:
    """
    Extract and parse a JSON object from an LLM response.

    The LLM may return:
    - Pure JSON
    - JSON wrapped in ```json ... ```
    - Extra explanation before or after JSON

    This function tries to recover the JSON object safely.
    """
    if not text or not text.strip():
        raise ValueError("Empty LLM response. Cannot parse JSON.")

    cleaned = text.strip()

    # Remove markdown code fences if present
    cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    # First attempt: direct JSON parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Second attempt: extract the largest JSON-like object
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in LLM response:\n{text}")

    json_str = match.group(0)

    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"Failed to parse JSON from LLM response.\nError: {e}\nRaw response:\n{text}"
        )