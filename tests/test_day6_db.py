from src.db import (
    init_db,
    save_analysis,
    get_analysis_history,
    get_analysis_by_id
)
from src.scoring import get_score_label


sample_resume_json = {
    "name": "Nguyen Van A",
    "skills": {
        "programming": ["Python", "SQL"]
    }
}

sample_jd_json = {
    "job_title": "AI Engineer Intern",
    "company": "Example AI Lab",
    "required_skills": ["Python", "SQL", "RAG"]
}

sample_match_result = {
    "matched_required_skills": ["Python", "SQL"],
    "missing_required_skills": ["RAG"],
    "matched_preferred_skills": [],
    "missing_preferred_skills": []
}

sample_score_result = {
    "final_score": 66.67,
    "required_score": 66.67,
    "preferred_score": 0
}


if __name__ == "__main__":
    init_db()

    score_label = get_score_label(sample_score_result["final_score"])

    inserted_id = save_analysis(
        resume_json=sample_resume_json,
        jd_json=sample_jd_json,
        match_result=sample_match_result,
        score_result=sample_score_result,
        recommendations="Sample recommendations",
        learning_roadmap="Sample roadmap",
        cover_letter="Sample cover letter",
        score_label=score_label
    )

    print(f"Inserted ID: {inserted_id}")

    history = get_analysis_history(limit=5)
    print("History:")
    print(history)

    record = get_analysis_by_id(inserted_id)
    print("Loaded record:")
    print(record)