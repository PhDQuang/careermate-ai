from src.skill_matcher import match_skills
from src.scoring import calculate_match_score
from src.chatbot import answer_chatbot_question


sample_resume_json = {
    "name": "Nguyen Van A",
    "skills": {
        "programming": ["Python", "SQL"],
        "machine_learning": ["Machine Learning", "scikit-learn"],
        "tools": ["Git", "Streamlit"]
    },
    "projects": [
        {
            "name": "Movie Recommendation System",
            "description": "Built a recommendation system using collaborative filtering.",
            "technologies": ["Python", "pandas", "scikit-learn"]
        }
    ]
}

sample_jd_json = {
    "job_title": "AI Engineer Intern",
    "company": "Example AI Lab",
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
        "ChromaDB",
        "Streamlit"
    ]
}


if __name__ == "__main__":
    match_result = match_skills(sample_resume_json, sample_jd_json)
    score_result = calculate_match_score(match_result)

    question = "Tôi nên học kỹ năng nào trước để phù hợp hơn với JD này?"

    answer = answer_chatbot_question(
        user_question=question,
        resume_json=sample_resume_json,
        jd_json=sample_jd_json,
        match_result=match_result,
        score_result=score_result
    )

    print(answer)