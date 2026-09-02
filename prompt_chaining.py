import os
import requests
from dotenv import load_dotenv

load_dotenv()
my_api_key = os.getenv("OPENROUTER_API_KEY")
if not my_api_key:
    raise ValueError("OPENROUTER_API_KEY not present")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-3.7-flash"


def get_ans(user_prompt, system_prompt):
    response = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {my_api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=60,
    )
    if not response.ok:
        raise RuntimeError(f"OpenRouter {response.status_code}: {response.text}")
    return response.json()["choices"][0]["message"]["content"]

def step1_skills_extract(resume):
    system_prompt=""" You are a professional HR assistant read the candidate resume and then extract only the skills mentioned in the resume.Do not invent any new skills by yourself"""

    user_prompt=f""" Please extract the skills from this candidate resume {resume}"""

    return get_ans(user_prompt,system_prompt)

def step2_jdskills_extract(jd):
    system_prompt=""" You are a professional HR assistant read the jd and then extract only the skills mentioned in the jd.Do not invent any new skills by yourself"""

    user_prompt=f""" Please extract the skills from this jdresume {jd}"""

    return get_ans(user_prompt,system_prompt)

def score_candidate(cand_skills,jd_skills):
    system_prompt=""" You are a professional HR assistant given the candidate skills and the jd skills match them and produce a score between 1-100 and also produce a verdict why did you gave this score.Do not invent any new thing  by yourself """

    user_prompt=F""" Take this candidate skills {cand_skills} and these jd skills {jd_skills} and give me the score and verdict"""

    return get_ans(user_prompt,system_prompt)

resume=""" JOY ASTURAY
Backend / AI Engineer
Email: joy@example.com | Location: India

SUMMARY
Python developer learning LLMs, APIs, and prompt engineering. Built small tools that call Gemini and parse structured output.

SKILLS
Python, JavaScript, REST APIs, Git, SQL, Prompt Engineering, Google Gemini API, JSON, HTML, CSS, React, Vite

EXPERIENCE
Python Learning Projects | 2026
- Built a Gemini prompt-engineering script that returns JSON answers for customer support.
- Built a ReAct-style agent loop with calculate and get_population tools.
- Fetched live weather from the Open-Meteo API using Python requests.

Weather App | 2026
- Created a React + Vite frontend that displays current weather.

EDUCATION
B.Tech, Computer Science"""

jd=""" JOB TITLE: Junior AI Engineer

ABOUT THE ROLE
We need someone who can call LLM APIs, write clean Python, and turn messy text into structured data.

REQUIRED SKILLS
- Python
- REST APIs
- Prompt Engineering
- Google Gemini or OpenAI API
- JSON
- Git
- SQL

NICE TO HAVE
- React
- Docker
- FastAPI
- Unit testing

RESPONSIBILITIES
- Extract skills from resumes and job descriptions using LLMs
- Score candidates against a job description
- Keep prompts short, clear, and grounded in the given text"""

print("Step 1: extracting skills from resume...", flush=True)
cand_skills = step1_skills_extract(resume)
print(cand_skills, flush=True)

print("\nStep 2: extracting skills from JD...", flush=True)
jd_skills = step2_jdskills_extract(jd)
print(jd_skills, flush=True)

print("\nStep 3: scoring candidate...", flush=True)
print(score_candidate(cand_skills, jd_skills), flush=True)