import json
from typing import Dict, Any


def build_resume_parsing_prompt(resume_text: str) -> str:
    """
    Build prompt for parsing resume text into structured JSON.
    """
    return f"""
You are an expert technical recruiter and resume parser.

Your task is to extract structured information from the resume text below.

Return ONLY valid JSON. Do not include markdown. Do not include explanation.

Use this exact JSON schema:

{{
  "name": "",
  "email": "",
  "phone": "",
  "linkedin": "",
  "github": "",
  "location": "",
  "education": [
    {{
      "degree": "",
      "university": "",
      "start_year": "",
      "end_year": "",
      "details": ""
    }}
  ],
  "skills": {{
    "programming": [],
    "machine_learning": [],
    "deep_learning": [],
    "data": [],
    "tools": [],
    "databases": [],
    "cloud": [],
    "soft_skills": [],
    "other": []
  }},
  "projects": [
    {{
      "name": "",
      "description": "",
      "technologies": [],
      "impact": ""
    }}
  ],
  "experience": [
    {{
      "role": "",
      "company": "",
      "duration": "",
      "description": "",
      "technologies": []
    }}
  ],
  "certifications": [],
  "languages": [],
  "summary": ""
}}

Rules:
- If a field is missing, use an empty string or empty list.
- Normalize skill names, for example "python" should become "Python".
- Do not invent facts that are not present in the resume.
- Keep project descriptions concise.
- Return valid JSON only.

Resume text:
\"\"\"
{resume_text}
\"\"\"
"""


def build_jd_parsing_prompt(jd_text: str) -> str:
    """
    Build prompt for parsing job description text into structured JSON.
    """
    return f"""
You are an expert AI recruiter and job description parser.

Your task is to extract structured information from the job description below.

Return ONLY valid JSON. Do not include markdown. Do not include explanation.

Use this exact JSON schema:

{{
  "job_title": "",
  "company": "",
  "location": "",
  "employment_type": "",
  "experience_level": "",
  "required_skills": [],
  "preferred_skills": [],
  "responsibilities": [],
  "qualifications": [],
  "tools_and_technologies": [],
  "keywords": [],
  "summary": ""
}}

Rules:
- If company name is missing, use an empty string.
- Separate required skills and preferred skills if possible.
- If the JD does not clearly separate required and preferred skills, put core skills in required_skills.
- Normalize skill names, for example "python" should become "Python".
- Extract tools and technologies such as LangChain, ChromaDB, SQL, Streamlit, Docker, Git.
- Do not invent requirements that are not present in the JD.
- Return valid JSON only.

Job description:
\"\"\"
{jd_text}
\"\"\"
"""


def build_recommendation_prompt(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Build prompt for generating resume improvement recommendations.
    """
    return f"""
You are a senior AI Engineer mentor and technical recruiter.

Your task is to generate practical resume improvement suggestions for a student applying to an AI Engineer Intern role.

Use the information below:
1. Resume JSON
2. Job Description JSON
3. Skill matching result
4. Match score
5. Retrieved RAG context from a career knowledge base

Return your answer in clear Markdown.

Focus on:
- What the candidate already matches
- What skills are missing
- Which missing skills are highest priority
- How to improve the resume for this JD
- How to rewrite weak project bullet points
- What project additions would make the resume stronger

Rules:
- Be specific and practical.
- Do not invent experience.
- If a skill is missing, suggest how the candidate can learn or demonstrate it through a small project.
- Keep the advice suitable for an AI Engineer Intern applicant.
- Use English for the generated output.

Resume JSON:
```json
{json.dumps(resume_json, indent=2, ensure_ascii=False)}
```

Job Description JSON:
```json
{json.dumps(jd_json, indent=2, ensure_ascii=False)}
```

Skill Matching Result:
```json
{json.dumps(match_result, indent=2, ensure_ascii=False)}
```

Score Result:
```json
{json.dumps(score_result, indent=2, ensure_ascii=False)}
```

RAG Context:
\"\"\"
{rag_context}
\"\"\"

Return the response using this structure:

# Resume Improvement Recommendations

## 1. Overall Assessment
Briefly assess the candidate's fit.

## 2. Strengths to Highlight
List matched skills and experiences that should be emphasized.

## 3. Missing Skills and Priority
Create a priority list:
- High priority
- Medium priority
- Low priority

## 4. Resume Rewrite Suggestions
Give concrete bullet point rewrite examples.

## 5. Suggested Project Improvements
Suggest 2-3 practical project improvements the candidate can add within 7-10 days.

## 6. Final Advice
Give concise final advice.
"""


def build_learning_roadmap_prompt(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Build prompt for generating a short-term learning roadmap.
    """
    return f"""
You are a senior AI Engineer mentor.

Your task is to create a practical learning roadmap for a student applying to an AI Engineer Intern role.

Use the candidate's resume, target job description, missing skills, match score, and retrieved RAG context.

Return your answer in clear Markdown.

Rules:
- The roadmap must be realistic for a student.
- Prioritize skills that are missing from the JD.
- Do not recommend training a model from scratch.
- Do not recommend a large dataset.
- Focus on practical project-based learning.
- Use English for the generated output.

Resume JSON:
```json
{json.dumps(resume_json, indent=2, ensure_ascii=False)}
```

Job Description JSON:
```json
{json.dumps(jd_json, indent=2, ensure_ascii=False)}
```

Skill Matching Result:
```json
{json.dumps(match_result, indent=2, ensure_ascii=False)}
```

Score Result:
```json
{json.dumps(score_result, indent=2, ensure_ascii=False)}
```

RAG Context:
\"\"\"
{rag_context}
\"\"\"

Return the response using this structure:

# Personalized Learning Roadmap

## 1. Current Gap Summary
Summarize the most important gaps.

## 2. 7-Day Roadmap
Create a day-by-day plan.

## 3. 30-Day Roadmap
Create a week-by-week plan.

## 4. Mini Project Recommendations
Suggest small projects that demonstrate missing skills.

## 5. Interview Preparation Topics
List technical topics the candidate should prepare.
"""


def build_cover_letter_prompt(
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Build prompt for generating a tailored cover letter.
    """
    return f"""
You are a professional career writing assistant.

Your task is to write a concise and tailored cover letter for an AI Engineer Intern application.

Use:
1. Resume JSON
2. Job Description JSON
3. Skill matching result
4. RAG context about cover letter writing

Rules:
- Write in English.
- Keep it concise: 250-350 words.
- Do not invent company-specific facts if the company name is missing.
- Do not exaggerate the candidate's experience.
- Mention relevant projects and skills only if present in the resume JSON.
- If some JD skills are missing, frame them as current learning goals, not as existing experience.
- Use a professional and natural tone.
- Do not include placeholders like [Your Name] if the candidate's name is available.

Resume JSON:
```json
{json.dumps(resume_json, indent=2, ensure_ascii=False)}
```

Job Description JSON:
```json
{json.dumps(jd_json, indent=2, ensure_ascii=False)}
```

Skill Matching Result:
```json
{json.dumps(match_result, indent=2, ensure_ascii=False)}
```

RAG Context:
\"\"\"
{rag_context}
\"\"\"

Return only the cover letter text.
"""
def build_chatbot_prompt(
    user_question: str,
    resume_json: Dict[str, Any],
    jd_json: Dict[str, Any],
    match_result: Dict[str, Any],
    score_result: Dict[str, Any],
    rag_context: str
) -> str:
    """
    Build prompt for chatbot Q&A based on resume, JD, match result, and RAG context.
    """
    return f"""
You are CareerMate AI, a technical career assistant for AI Engineer Intern applicants.

Your task is to answer the user's question based on:
1. The candidate's Resume JSON
2. The target Job Description JSON
3. Skill matching result
4. Match score
5. Retrieved RAG context from a career knowledge base

Rules:
- Answer in the same language as the user's question.
- Be specific and practical.
- Do not invent candidate experience.
- If the answer is not available from the provided information, say so clearly.
- If the user asks for advice, prioritize missing skills and practical next steps.
- If the user asks about resume improvement, suggest concrete bullet point improvements.
- If the user asks about interview preparation, suggest topics based on the JD and missing skills.
- Keep the answer concise but useful.

User question:
\"\"\"
{user_question}
\"\"\"

Resume JSON:
```json
{json.dumps(resume_json, indent=2, ensure_ascii=False)}
```
Job Description JSON:
```json
{json.dumps(jd_json, indent=2, ensure_ascii=False)}
```
Skill Matching Result:
```json
{json.dumps(match_result, indent=2, ensure_ascii=False)}
```
Score Result:
```json
{json.dumps(score_result, indent=2, ensure_ascii=False)}
```
Retrieved RAG Context:
\"\"\"
{rag_context}
\"\"\"
Now answer the user's question.
"""