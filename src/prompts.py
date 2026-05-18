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