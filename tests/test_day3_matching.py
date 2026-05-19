from src.skill_matcher import match_skills
from src.scoring import calculate_match_score, get_score_label


sample_resume_json = {
    "name": "Nguyen Van A",
    "skills": {
        "programming": ["Python", "SQL"],
        "machine_learning": ["Machine Learning", "scikit-learn"],
        "deep_learning": ["PyTorch"],
        "tools": ["Git", "Streamlit"],
        "databases": ["SQLite"]
    },
    "projects": [
        {
            "name": "Movie Recommendation System",
            "technologies": ["Python", "pandas", "scikit-learn"]
        }
    ]
}


sample_jd_json = {
    "job_title": "AI Engineer Intern",
    "required_skills": [
        "Python",
        "Machine Learning",
        "SQL",
        "Git",
        "Prompt Engineering"
    ],
    "preferred_skills": [
        "LangChain",
        "RAG",
        "Vector Database",
        "Streamlit",
        "SQLite"
    ]
}


if __name__ == "__main__":
    match_result = match_skills(sample_resume_json, sample_jd_json)
    score_result = calculate_match_score(match_result)

    print("=== Match Result ===")
    print(match_result)

    print("\n=== Score Result ===")
    print(score_result)

    print("\n=== Label ===")
    print(get_score_label(score_result["final_score"]))