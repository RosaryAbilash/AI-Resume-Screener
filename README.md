# AI Resume Screener 

An AI-powered resume screening application built with **FastAPI** and **LangChain**. This tool evaluates candidate resumes against job descriptions, providing both a rule-based skill matching score and an LLM-driven hiring decision (Shortlist, Maybe, Reject) with reasoning.

## Features

* **PDF Resume Parsing:** Extracts clean text from uploaded PDF resumes using PyMuPDF.
* **LLM Entity Extraction:** Intelligently extracts structured data (Name, Skills, Experience, Projects, Education) from raw resume text.
* **Smart JD Parsing:** Extracts required skills, minimum experience, and roles from raw job descriptions.
* **Dual Evaluation System:**
    * **Rule-Based Match:** Computes an objective score based on skill intersection and experience ratios.
    * **LLM Decision:** Analyzes the context, matched/missing skills, and scores to recommend a final hiring decision (`Shortlist`, `Maybe`, `Reject`).
* **Web Interface:** Clean and simple UI to paste Job Descriptions, upload resumes, and view detailed analysis results instantly.

## Tech Stack

* **Backend:** FastAPI, Python 
* **AI/NLP:** LangChain, Ollama LLM Integration
* **Document Processing:** PyMuPDF
* **Frontend:** HTML5, JavaScript, Jinja2Templates



## API Endpoints

### `GET /`
Serves the main web interface.

### `POST /analyze`
Analyzes a resume against a job description.
* **Form Data:**
    * `jd` (string): The text of the Job Description.
    * `file` (file): The PDF resume.
* **Response:** JSON containing manual scores, matched/missing skills, and the LLM's final decision and reasoning.



