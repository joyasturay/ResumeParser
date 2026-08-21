# Resume Matcher

A small Python script that reads a job description, parses resumes from PDF/DOCX files, and ranks candidates with Gemini.

It does four things:

1. Turns a job description into structured fields (`role`, skills, education, …)
2. Reads every `.pdf` and `.docx` in the `resumes/` folder
3. Turns each resume into structured fields (`name`, skills, experience, …)
4. Scores each resume against the job and prints the top 2 and lowest 2

The LLM returns JSON. Pydantic checks that JSON before the rest of the program uses it.

## Setup

Use the existing virtualenv, or create one:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install python-dotenv google-genai pydantic pypdf python-docx
```

Create a `.env` file in this folder:

```
GEMINI_API_KEY=your_key_here
```

## How to run

1. Put resume files in `resumes/` (`.pdf` or `.docx`).
2. Edit the `job_description` string in `resume_parser.py` if you want a different role.
3. Run:

```bash
python resume_parser.py
```

With only one resume, that person will show up in both the top 2 and the lowest 2. Add more files to get a real ranking.

Each resume makes two Gemini calls (parse, then score), plus one call for the job description. `time.sleep(2)` sits between calls so you are less likely to hit rate limits.

## Main pieces in `resume_parser.py`

| Piece | Role |
|---|---|
| `JobD` | Shape of a parsed job description |
| `Resume` / `Experience` | Shape of a parsed resume |
| `MatchResult` | Score (0–100) plus extra details |
| `model_json_schema()` | Turns a Pydantic class into JSON Schema for the prompt |
| `parse_resume()` | Sends resume text to Gemini, returns a `Resume` |
| `read_pdf` / `read_docx` / `read_resume` | Pulls plain text out of a file |
| `final_score()` | Compares `job` and `resume`, returns a `MatchResult` |

The score is the model's judgment, not a strict formula. Treat it as a ranking aid, not an exact match percentage.
