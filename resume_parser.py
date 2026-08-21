import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel
import json
import time
from pathlib import Path
from pypdf import PdfReader
from docx import Document
load_dotenv()
my_api_key=os.getenv("GEMINI_API_KEY")

if not my_api_key:
    raise ValueError("GEMINI_API_KEY is missing. Put it in your .env file.")

client=genai.Client(api_key=my_api_key)
model="gemini-3.5-flash"

class JobD(BaseModel):
    role:str
    required_skills:list[str]
    preferred_skills:list[str]
    minimum_experience:float | None
    education_requirement:list[str]
    responsibilities:list[str]

jobd_schema=JobD.model_json_schema()
job_description = """
We are hiring a Software Development Engineer.

Required: Python, data structures, algorithms, bachelor's degree in CS or related field.

Preferred: AWS, SQL, internships, Git.

Responsibilities: write clean code, do code reviews, work in an agile team.
"""

system_prompt = f"""
You are an expert HR assistant.
Extract structured information from the job description.

Return ONLY valid JSON matching this schema:
{jobd_schema}

Do NOT return the schema itself.
Do NOT return fields like "properties", "title", or "type".
Fill the schema with actual information from the job description.

If minimum_experience is not mentioned, return null.
If a list has no information, return an empty list.
Do not invent information.
"""

user_prompt = f"""
Analyze the following job description:

{job_description}
"""

response = client.models.generate_content(
    model=model,
    contents=user_prompt,
    config=types.GenerateContentConfig(
        system_instruction=system_prompt,
        response_mime_type="application/json",
    ),
)

raw_json = response.text
print(raw_json)

job_data = json.loads(raw_json)
job = JobD(**job_data)

print(job.role)
print(job.required_skills)
print(job.minimum_experience)
print(job.education_requirement)

class Experience(BaseModel):
    company:str | None =None
    role:str | None= None
    duration: str | None=None
    skills_used: list[str] =[]

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    certifications: list[str] = []

resume_schema=Resume.model_json_schema()

def parse_resume(resume_text):
    system_prompt=f"""
        You are an expert resume parser.
    Extract information from the resume based on its meaning,
    not only based on exact section headings.
    Internships count as experience.
    Skills can appear in skills, work experience, or projects.
    Return ONLY valid JSON matching this schema:
    {resume_schema}
    Do not invent information.
    If a value is not available, return null.
    If a list has no information, return an empty list.
    """
    user_prompt = f"""
    Parse the following resume:
    {resume_text}
    """
    response=client.models.generate_content(
        model=model,
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
        ),
    )

    data=json.loads(response.text)
    resume=Resume(**data)
    return resume


def read_pdf(file_path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

def read_docx(file_path):
    document = Document(file_path)
    text = ""
    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"
    return text

def read_resume(file_path):
    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)
    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)
    else:
        return None


class MatchResult(BaseModel):
    score:int
    details:dict

def final_score(job,resume):
    match_schema=MatchResult.model_json_schema()
    prompt=f"""
        You are an HR recruiter.
    Compare the candidate's resume with the job description.
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}
    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    Return ONLY valid JSON matching this schema:
    {match_schema}
    In details include:
    - matching skills
    - missing important skills
    - whether experience requirement is met
    - a short final verdict
    score should be a number from 0 to 100.
    Keep it concise.
    """
    response=client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        ),
    )

    data=json.loads(response.text)
    return MatchResult(**data)

resume_folder = Path("resumes")
all_results = []

for file_path in resume_folder.iterdir():
    if file_path.suffix.lower() not in [".pdf", ".docx"]:
        continue

    print("\nProcessing:", file_path.name)

    resume_text = read_resume(file_path)
    parsed_resume = parse_resume(resume_text)
    time.sleep(2)

    result = final_score(job, parsed_resume)
    time.sleep(2)

    print("Score:", result.score)

    all_results.append({
        "name": parsed_resume.name,
        "score": result.score,
        "details": result.details,
    })

all_results.sort(key=lambda candidate: candidate["score"], reverse=True)

top_2 = all_results[:2]
worst_2 = all_results[-2:]

print("\nTOP 2 CANDIDATES")
for candidate in top_2:
    print(candidate["name"], "-", candidate["score"], "%")
    print(candidate["details"])

print("\nLOWEST 2 CANDIDATES")
for candidate in worst_2:
    print(candidate["name"], "-", candidate["score"], "%")
    print(candidate["details"])