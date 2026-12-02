import os
import json
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
]

PROMPT = """Tum ek expert resume coach ho.
Neeche diye gaye resume ko review karo.

Rules:
- Sirf wahi facts use karo jo resume mein diye gaye hain
- Koi number, tool ya claim khud mat banao

Jawab sirf JSON mein do, is format mein:
{{"score": 1 se 10 ke beech number, "strengths": ["..."], "improvements": ["..."], "rewritten_summary": "..."}}

Resume:
{resume}"""


def review_resume(resume_text, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                r = client.models.generate_content(
                    model=model,
                    contents=PROMPT.format(resume=resume_text),
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )
                return json.loads(r.text)
            except errors.ServerError:
                time.sleep(2 ** attempt)
            except errors.ClientError:
                break
            except json.JSONDecodeError:
                time.sleep(1)
    return None


# File se resume padho
with open("my_resume.txt", "r", encoding="utf-8") as f:
    resume_text = f.read()

result = review_resume(resume_text)

if result:
    print("Score:", result["score"])

    print("\nStrengths:")
    for s in result["strengths"]:
        print("-", s)

    print("\nImprovements:")
    for i in result["improvements"]:
        print("-", i)

    print("\nRewritten summary:\n", result["rewritten_summary"])
else:
    print("Review nahi mil paya, thodi der baad try karo.")