import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

# .env se API key padho aur Gemini client banao
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Fallback list: pehla model fail ho to agla try hoga
MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
]


def ask_llm(prompt, retries=2):
    # Har model ko baari-baari try karo
    for model in MODELS:
        for attempt in range(retries):
            try:
                r = client.models.generate_content(model=model, contents=prompt)
                return r.text
            except errors.ServerError:
                # 503: server busy, thoda ruk ke dobara (1s, phir 2s)
                time.sleep(2 ** attempt)
            except errors.ClientError:
                # 404/429: is model ko chhodo, agle pe jao
                break
    return "Abhi koi model available nahi hai."


resume_line = "Fixed UI issues using jQuery at Zensar."

# Prompt 1: vague (koi rule nahi)
p1 = f"Improve this resume line: {resume_line}"

# Prompt 2: role + rules (control zyada)
p2 = f"""Tum ek expert resume coach ho.
Neeche di gayi resume line ko improve karo.

Rules:
- Strong action verb se shuru karo
- Sirf wahi tools likho jo resume line mein pehle se likhe hain
- Ek line mein likho, 20 words se kam
- Sirf wahi facts use karo jo resume line mein diye gaye hain
- Koi number, percentage ya claim khud mat banao

Resume line: {resume_line}"""

# Prompt 3: few-shot (examples dekhkar model style pakadta hai)
p3 = f"""Tum ek expert resume coach ho.  Resume lines ko improve karo.

Example 1
Before: Made some pages for the company.
After: Developed 5 responsive web pages using HTML5 and CSS3, improving mobile usability.

Example 2
Before: Worked on API stuff.
After: Integrated REST APIs with a React frontend, enabling real-time data display.

Example 3 
Before: Fixed browser problems.
After: Resolved cross-browser compatibility issues in jQuery-based UI, ensuring consistent behavior across chrome, Firefox and Edge.

Rule: Koi naya claim ya number mat jodo jo Before line mein nahi hai.
Ab yeh line improve karo:
Before: {resume_line}
After:"""

# Teeno prompts chalao aur output dikhao
for name, p in [("Vague", p1), ("Clear rules", p2), ("Examples", p3)]:
    print(f"--- {name} ---")
    print(ask_llm(p))
    print()