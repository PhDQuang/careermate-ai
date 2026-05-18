from typing import Dict, Any

from src.llm import get_llm
from src.prompts import build_resume_parsing_prompt
from src.json_utils import extract_json_from_text


def parse_resume_to_json(resume_text: str) -> Dict[str, Any]:
    """
    Parse resume text into structured JSON using an LLM.
    """
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty. Please upload a valid PDF.")

    prompt = build_resume_parsing_prompt(resume_text)

    llm = get_llm()
    raw_response = llm.generate_text(prompt)

    parsed_json = extract_json_from_text(raw_response)

    return parsed_json