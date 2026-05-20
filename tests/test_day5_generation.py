from src.skill_matcher import match_skills
from src.scoring import calculate_match_score
from src.rag import retrieve_context, format_retrieved_context
from src.recommendation import (
    generate_resume_recommendations,
    generate_learning_roadmap
)
from src.cover_letter import generate_cover_letter


sample_resume_json = {
    "name": "Nguyen Van A",
    "email": "nguyenvana@example.com",
    "education": [
        {
            "degree": "BSc in Artificial Intelligence",
            "university": "ABC University",
            "start_year": "2022",
            "end_year": "2026",
            "details": ""
        }
    ],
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
            "description": "Built a recommendation system using collaborative filtering.",
            "technologies": ["Python", "pandas", "scikit-learn"],
            "impact": ""
        }
    ],
    "experience": [],
    "certifications": []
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
    ],
    "responsibilities": [
        "Build AI agent prototypes",
        "Develop RAG pipelines",
        "Integrate LLM APIs into Python applications"
    ],
    "experience_level": "Intern"
}


if __name__ == "__main__":
    print("Matching skills...")
    match_result = match_skills(sample_resume_json, sample_jd_json)
    score_result = calculate_match_score(match_result)

    print("Retrieving RAG context...")
    query = "How to improve a resume and learning plan for AI Engineer Intern role?"
    retrieved_docs = retrieve_context(query=query, k=4)
    rag_context = format_retrieved_context(retrieved_docs)

    print("\nGenerating recommendations...")
    recommendations = generate_resume_recommendations(
        resume_json=sample_resume_json,
        jd_json=sample_jd_json,
        match_result=match_result,
        score_result=score_result,
        rag_context=rag_context
    )
    print(recommendations)

    print("\nGenerating learning roadmap...")
    roadmap = generate_learning_roadmap(
        resume_json=sample_resume_json,
        jd_json=sample_jd_json,
        match_result=match_result,
        score_result=score_result,
        rag_context=rag_context
    )
    print(roadmap)

    print("\nGenerating cover letter...")
    cover_letter = generate_cover_letter(
        resume_json=sample_resume_json,
        jd_json=sample_jd_json,
        match_result=match_result,
        rag_context=rag_context
    )
    print(cover_letter)