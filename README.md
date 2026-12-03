# AI Journey

Learning AI app development with the Gemini API.

## Resume Reviewer

Reads a resume text file and returns a score, strengths,
improvements and a rewritten summary.

Features:
- Structured JSON output
- Retry on server errors and fallback across models
- Prompt rules to reduce hallucination

## Setup

1. Create a virtual environment
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and add your Gemini API key
4. Run: `python resume_reviewer.py`

## What I learned

- Prompt engineering
- Hallucination and how to reduce it
- Structured JSON output
- Error handling: retry and fallback