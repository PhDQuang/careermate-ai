from typing import Dict, Any

from src.llm import get_llm
from src.rag import retrieve_context, format_retrieved_context
from src.prompts import build_chatbot_prompt


def answer_chatbot_question(
    user_question: str,
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any]
) -> str:
    """
    Answer a user question using resume, JD, match result, score, and RAG context.
    """
    if not user_question or not user_question.strip():
        raise ValueError("User question is empty.")

    if not resume_json:
        raise ValueError("resume_json is missing.")

    if not jd_json:
        raise ValueError("jd_json is missing.")

    if not match_result:
        raise ValueError("match_result is missing.")

    if not score_result:
        raise ValueError("score_result is missing.")

    # Retrieve fresh RAG context for each user question.
    retrieved_docs = retrieve_context(query=user_question, k=4)
    rag_context = format_retrieved_context(retrieved_docs)

    prompt = build_chatbot_prompt(
        user_question=user_question,
        resume_json=resume_json,
        jd_json=jd_json,
        match_result=match_result,
        score_result=score_result,
        rag_context=rag_context
    )

    llm = get_llm()
    answer = llm.generate_text(prompt)

    return answer