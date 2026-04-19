from fastapi import APIRouter, UploadFile, File, Form
from core.loader import file_loader
from core.loader import extract_resume_data
from core.loader import parse_job_description
from core.loader import compute_match
from core.loader import generate_decision
from core.loader import rule_based_decision
from llm.llm_client import get_llm

router = APIRouter()

llm = get_llm()

@router.post("/analyze")
async def analyze_resume(jd: str = Form(...), file: UploadFile = File(...)):
    try:
    
        # Save uploaded file temporarily
        file_path = f"temp_{file.filename}"
        with open(file_path, "wb") as f:
            f.write(await file.read())

        resume_text = file_loader(file_path)

        resume_data = extract_resume_data(llm, resume_text)

        jd_data = parse_job_description(llm, jd)

        match = compute_match(resume_data, jd_data)

        final_decision = generate_decision(llm, match, resume_data, jd_data)
        manual_score = match["final_score"]
        manual_decision = rule_based_decision(manual_score)

        # final_decision["Manual_Decision"] = manual_decision

        return {
        "manual": {
            "score": match["final_score"],
            "decision": manual_decision,
            "matched_skills": match["matched_skills"],
            "missing_skills": match["missing_skills"]
        },
        "llm": final_decision}
    
    except Exception as e:
        import traceback
        traceback.print_exc()   
        return {"error": str(e)}