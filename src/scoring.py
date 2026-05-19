from typing import Dict, Any


def safe_divide(numerator: int, denominator: int) -> float:
    """
    Safely divide two numbers.
    Return 0.0 if denominator is zero.
    """
    if denominator == 0:
        return 0.0

    return numerator / denominator


def calculate_match_score(match_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate resume-JD match score.

    Formula:
        required_score = matched_required / total_required
        preferred_score = matched_preferred / total_preferred

        final_score = required_score * 0.7 + preferred_score * 0.3

    If preferred skills are empty, required skills receive 100% weight.
    """
    required_skills = match_result.get("required_skills", [])
    preferred_skills = match_result.get("preferred_skills", [])

    matched_required = match_result.get("matched_required_skills", [])
    matched_preferred = match_result.get("matched_preferred_skills", [])

    total_required = len(required_skills)
    total_preferred = len(preferred_skills)

    matched_required_count = len(matched_required)
    matched_preferred_count = len(matched_preferred)

    required_score = safe_divide(matched_required_count, total_required)
    preferred_score = safe_divide(matched_preferred_count, total_preferred)

    if total_required > 0 and total_preferred > 0:
        final_score = required_score * 0.7 + preferred_score * 0.3
    elif total_required > 0:
        final_score = required_score
    elif total_preferred > 0:
        final_score = preferred_score
    else:
        final_score = 0.0

    return {
        "required_score": round(required_score * 100, 2),
        "preferred_score": round(preferred_score * 100, 2),
        "final_score": round(final_score * 100, 2),
        "matched_required_count": matched_required_count,
        "total_required_count": total_required,
        "matched_preferred_count": matched_preferred_count,
        "total_preferred_count": total_preferred
    }


def get_score_label(final_score: float) -> str:
    """
    Convert numeric score to a human-readable label.
    """
    if final_score >= 80:
        return "Strong Match"

    if final_score >= 60:
        return "Good Match"

    if final_score >= 40:
        return "Partial Match"

    return "Low Match"