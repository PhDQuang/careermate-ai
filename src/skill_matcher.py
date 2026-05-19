from typing import Dict, Any, List, Set


SKILL_SYNONYMS = {
    "ml": "machine learning",
    "machine learning fundamentals": "machine learning",
    "deep learning basics": "deep learning",
    "dl": "deep learning",
    "llms": "llm",
    "large language models": "llm",
    "large language model": "llm",
    "retrieval augmented generation": "rag",
    "retrieval-augmented generation": "rag",
    "vector databases": "vector database",
    "chromadb": "chroma",
    "chroma db": "chroma",
    "sqlite3": "sqlite",
    "postgres": "postgresql",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "pytorch": "torch",
    "streamlit app": "streamlit",
    "git/github": "git",
    "github": "git",
    "api": "apis",
    "llm api": "llm apis",
    "prompt engineering": "prompt engineering",
}


def normalize_skill(skill: str) -> str:
    """
    Normalize a skill string for matching.

    Example:
        " Python " -> "python"
        "ChromaDB" -> "chroma"
    """
    if not skill:
        return ""

    normalized = skill.strip().lower()

    # Basic cleanup
    normalized = normalized.replace("_", " ")
    normalized = normalized.replace("-", " ")
    normalized = " ".join(normalized.split())

    # Restore common technical names after cleanup
    normalized = normalized.replace("scikit learn", "scikit-learn")

    # Apply synonym mapping
    normalized = SKILL_SYNONYMS.get(normalized, normalized)

    return normalized


def flatten_resume_skills(resume_json: Dict[str, Any]) -> List[str]:
    """
    Extract all skills from resume_json into a single flat list.

    Expected resume_json["skills"] format:
    {
        "programming": ["Python", "SQL"],
        "machine_learning": ["scikit-learn"],
        ...
    }
    """
    skills = resume_json.get("skills", {})

    flat_skills = []

    if isinstance(skills, dict):
        for _, skill_list in skills.items():
            if isinstance(skill_list, list):
                flat_skills.extend(skill_list)

    elif isinstance(skills, list):
        flat_skills.extend(skills)

    # Also extract technologies from projects
    projects = resume_json.get("projects", [])
    if isinstance(projects, list):
        for project in projects:
            if isinstance(project, dict):
                technologies = project.get("technologies", [])
                if isinstance(technologies, list):
                    flat_skills.extend(technologies)

    # Also extract technologies from experience
    experiences = resume_json.get("experience", [])
    if isinstance(experiences, list):
        for exp in experiences:
            if isinstance(exp, dict):
                technologies = exp.get("technologies", [])
                if isinstance(technologies, list):
                    flat_skills.extend(technologies)

    # Remove empty values and duplicates while preserving readable original values
    cleaned = []
    seen = set()

    for skill in flat_skills:
        if not isinstance(skill, str):
            continue

        skill_clean = skill.strip()
        skill_norm = normalize_skill(skill_clean)

        if skill_norm and skill_norm not in seen:
            cleaned.append(skill_clean)
            seen.add(skill_norm)

    return cleaned


def normalize_skill_list(skills: List[str]) -> Set[str]:
    """
    Convert a list of skills into a normalized set.
    """
    normalized_skills = set()

    for skill in skills:
        if isinstance(skill, str):
            normalized = normalize_skill(skill)
            if normalized:
                normalized_skills.add(normalized)

    return normalized_skills


def is_skill_matched(jd_skill: str, resume_skill_set: Set[str]) -> bool:
    """
    Check whether one JD skill is matched by resume skills.

    Matching strategy:
    1. Exact normalized match.
    2. Partial phrase match for related terms.

    Example:
        JD: "Machine Learning"
        Resume: "Machine Learning fundamentals"
    """
    jd_norm = normalize_skill(jd_skill)

    if not jd_norm:
        return False

    # Exact match
    if jd_norm in resume_skill_set:
        return True

    # Partial match
    for resume_skill in resume_skill_set:
        if jd_norm in resume_skill or resume_skill in jd_norm:
            return True

    return False


def split_matched_and_missing(
    jd_skills: List[str],
    resume_skill_set: Set[str]
) -> Dict[str, List[str]]:
    """
    Split JD skills into matched and missing lists.
    """
    matched = []
    missing = []

    for skill in jd_skills:
        if not isinstance(skill, str) or not skill.strip():
            continue

        if is_skill_matched(skill, resume_skill_set):
            matched.append(skill)
        else:
            missing.append(skill)

    return {
        "matched": matched,
        "missing": missing
    }


def match_skills(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Match resume skills against JD required and preferred skills.

    Returns:
        {
            "resume_skills": [...],
            "required_skills": [...],
            "preferred_skills": [...],
            "matched_required_skills": [...],
            "missing_required_skills": [...],
            "matched_preferred_skills": [...],
            "missing_preferred_skills": [...]
        }
    """
    resume_skills = flatten_resume_skills(resume_json)
    resume_skill_set = normalize_skill_list(resume_skills)

    required_skills = jd_json.get("required_skills", [])
    preferred_skills = jd_json.get("preferred_skills", [])

    if not isinstance(required_skills, list):
        required_skills = []

    if not isinstance(preferred_skills, list):
        preferred_skills = []

    required_result = split_matched_and_missing(
        jd_skills=required_skills,
        resume_skill_set=resume_skill_set
    )

    preferred_result = split_matched_and_missing(
        jd_skills=preferred_skills,
        resume_skill_set=resume_skill_set
    )

    return {
        "resume_skills": resume_skills,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "matched_required_skills": required_result["matched"],
        "missing_required_skills": required_result["missing"],
        "matched_preferred_skills": preferred_result["matched"],
        "missing_preferred_skills": preferred_result["missing"]
    }