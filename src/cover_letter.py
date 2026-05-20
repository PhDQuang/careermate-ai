from typing import Dict, Any

from src.llm import get_llm
from src.prompts import build_cover_letter_prompt


def generate_cover_letter(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Generate a tailored cover letter using LLM and RAG context.
    """
    if not resume_json:
        raise ValueError("resume_json is missing.")

    if not jd_json:
        raise ValueError("jd_json is missing.")

    if not match_result:
        raise ValueError("match_result is missing.")

    prompt = build_cover_letter_prompt(
        resume_json=resume_json,
        jd_json=jd_json,
        match_result=match_result,
        rag_context=rag_context
    )

    llm = get_llm()
    return llm.generate_text(prompt)