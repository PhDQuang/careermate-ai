from typing import Dict, Any

from src.llm import get_llm
from src.prompts import build_jd_parsing_prompt
from src.json_utils import extract_json_from_text


def parse_jd_to_json(jd_text: str) -> Dict[str, Any]:
    """
    Parse job description text into structured JSON using an LLM.
    """
    if not jd_text or not jd_text.strip():
        raise ValueError("Job description text is empty.")

    prompt = build_jd_parsing_prompt(jd_text)

    llm = get_llm()
    raw_response = llm.generate_text(prompt)

    parsed_json = extract_json_from_text(raw_response)

    return parsed_json