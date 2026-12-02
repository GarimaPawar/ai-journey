import os
import json 
import time 
from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

#.env se key padho, client banao
load_dotenv()
client = genai.Client(api_key=os.getenv("Gemini_API_KEY"))

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
]

PROMPT = """Tum ek resume coach ho.
Neeche di gayi resume line ko review karo.

Rules:
- Sirf wahi facts use karo jo line mein diye gaye hain
- Koi number ya claim khud mat banao

Jawab sirf JSON mein do, is format mein:
{{"score": 1 se 10 ke beech number, "strengths": ["..."], "improvements": ["..."], "rewritten": "..."}}

Resume line: {line}"""


def review_line(line, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                r = client.models.generate_content(
                    model=model,
                    contents=PROMPT.format(line=line),
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )
                # text ko python dictionary mein badlo
                return json.loads(r.text)
            except errors.ServeError:
                time.sleep(2 ** attempt)
            except errors.ClientError:
                break
            except json.JSONDecodeError:
                #model ne galat JSON diya,dobara try
                time.sleep(1)
    return None


result = review_line("Fixed UI issues using jQuery at Zensar.")

if result:
    print("Score:", result["score"])

    print("\nStrengths:")
    for s in result["strengths"]:
        print("-", s)

    print("\nImprovements:")
    for i in result["improvements"]:
        print("-", i)

    print("\nRewritten:", result["rewritten"])
else:
    print("Review nahi mil paya, thodi der baad try karo.")
