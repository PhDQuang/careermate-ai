from typing import Dict, Any

from src.llm import get_llm
from src.prompts import (
    build_recommendation_prompt,
    build_learning_roadmap_prompt
)


def generate_resume_recommendations(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Generate resume improvement recommendations using LLM and RAG context.
    """
    if not resume_json:
        raise ValueError("resume_json is missing.")

    if not jd_json:
        raise ValueError("jd_json is missing.")

    if not match_result:
        raise ValueError("match_result is missing.")

    if not score_result:
        raise ValueError("score_result is missing.")

    prompt = build_recommendation_prompt(
        resume_json=resume_json,
        jd_json=jd_json,
        match_result=match_result,
        score_result=score_result,
        rag_context=rag_context
    )

    llm = get_llm()
    return llm.generate_text(prompt)


def generate_learning_roadmap(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Generate personalized learning roadmap using LLM and RAG context.
    """
    if not resume_json:
        raise ValueError("resume_json is missing.")

    if not jd_json:
        raise ValueError("jd_json is missing.")

    if not match_result:
        raise ValueError("match_result is missing.")

    if not score_result:
        raise ValueError("score_result is missing.")

    prompt = build_learning_roadmap_prompt(
        resume_json=resume_json,
        jd_json=jd_json,
        match_result=match_result,
        score_result=score_result,
        rag_context=rag_context
    )

    llm = get_llm()
    return llm.generate_text(prompt)