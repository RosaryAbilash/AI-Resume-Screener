from langchain_community.document_loaders import PyMuPDFLoader
import json
import re

def file_loader(file):
    """Accepts File Path and returns Cleaned Full Resume Text"""
    loader = PyMuPDFLoader(file)
    documents = loader.load()
    text = ""
    for doc in documents:
        text += doc.page_content

    cleaned_text = preprocess_text(text)
    return cleaned_text


def preprocess_text(raw_text):
    """Accepts RAW text and returns Cleaned Text"""
    # REMOVE extra spaces and NORMALIZE line breaks
    text = " ".join(raw_text.splitlines())
    text = " ".join(text.split())

    return text.strip()

def extract_resume_data(llm, cleaned_data):
    """Accept: LLM model and Cleaned Data
       Return: Extracted Resume Data in Structured Format """
    
    PROMPT = f"""
    Extract the following Information from the resume Data:
    - Name
    - Skills (list)
    - Years of Experience
    - Projects
    - Education

    Rules:
    - Name must be the candidate's actual full name (NOT job title)
    - Skills must be a list of technical skills only
    - Experience should be total years (estimate if needed)
    - Projects must be ONLY real software projects (not events, awards, or institutions)
    - Skills must be only technical tools, languages, frameworks
    - Do not include duplicate or similar variations
    - Return valid JSON ONLY (no explanation, no text outside JSON)

    Return ONLY JSON format:
    {{
        "name": "",
        "skills": [],
        "experience_years": 0,
        "projects": [],
        "education": ""
    }}

    RESUME DATA: {cleaned_data}

    """

    response = llm.invoke(PROMPT)
    # return response
    try:
        return json.loads(response)
    except:
        # Extract JSON block using regex
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except:
                pass
        
        print("Failed to parse JSON")
        return None
    
def parse_job_description(llm, job_description):
    """Accepts: LLM Model and Job Description
       Returns: JSON Structured JD """
    
    PROMPT = f"""
    Extract following job requirements from given Job Description:

    - Role
    - Required skills
    - Minimum experience

    Rules:
    - Extract ALL explicitly mentioned technical skills
    - Infer obvious related skills ONLY if strongly implied
    - Role must be a standard job title (e.g., "Python Developer")
    - Experience must be numeric (default 0 if not mentioned)
    - Return valid JSON ONLY (no explanation, no text outside JSON)


    Return JSON:
    {{
        "role": "",
        "required_skills": [],
        "min_experience": 0
    }}

    Job Description: {job_description}
    """

    response = llm.invoke(PROMPT)

    try:
        return json.loads(response)
    except:
        matches = re.findall(r'\{[\s\S]*?\}', response)
        for match in matches:
            try:
                return json.loads(match)
            except:
                continue

        print("JSON Parsing Failed")
        print(response)
        return None
 
def skill_match(resume_data, jd_data):
    """Accepts: Structured Resume Data and Job Description
       Returns: Structured Skill Match Score"""
    resume_skills = resume_data['skills']
    jd_skills = jd_data['required_skills']

    resume_set = set([s.lower() for s in resume_skills])
    jd_set = set([s.lower() for s in jd_skills])

    matched = resume_set.intersection(jd_set)
    
    score = len(matched) / len(jd_set) if jd_set else 0

    return {
        "matched_skills": list(matched),
        "missing_skills": list(jd_set - resume_set),
        "score": round(score * 100, 2)
    }

def experience_match(resume_exp, jd_exp):
    if jd_exp == 0:
        return 100
    
    ratio = resume_exp / jd_exp
    return min(ratio * 100, 100)

def compute_match(resume_data, jd_data):
    skill_result = skill_match(resume_data, jd_data)
    
    exp_score = experience_match(
        resume_data["experience_years"],
        jd_data["min_experience"]
    )
    final = round((0.7 * skill_result["score"]) + (0.3 * exp_score), 2)
    

    return {
        "final_score": final,
        "skill_score": skill_result["score"],
        "experience_score": exp_score,
        "matched_skills": skill_result["matched_skills"],
        "missing_skills": skill_result["missing_skills"]
    }


def generate_decision(llm, final_score, resume_data, jd_data):
    """"Accepts: LLM Model, Final Score, Resume Data, JD
        Returns: Decision for the Role Matching"""
    
    PROMPT = f"""
You are a hiring assistant.

    Based on the evaluation, decide one:
    - "Shortlist"
    - "Maybe"
    - "Reject"

    Rules:
    - If score >= 75 → Shortlist
    - If score 50–74 → Maybe
    - If score < 50 → Reject
    - Reason must be atleast single line to one paragraph.
    - Must follow rules strictly

    Return ONLY JSON:

    {{
        "LLM_decision": "",
        "LLM_Score":0-100,
        "reason": ""
    }}

    Data:
    Matched Skills: {final_score['matched_skills']}
    Missing Skills: {final_score['missing_skills']}
    Final Score: {final_score['final_score']}
    Resume Skills: {resume_data['skills']}
    JD: {jd_data}
    """
    response = llm.invoke(PROMPT)

    try:
        return json.loads(response)
    except:
        print("Decision parsing failed")
        print(response)
        return None

def rule_based_decision(score):
    if score >= 60:
        return "Shortlist"
    elif score >= 40:
        return "Maybe"
    else:
        return "Reject"

