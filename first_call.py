import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import errors

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Pehla model fail ho to agla try hoga
MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash-lite",
    "gemma-4-26b-a4b-it",
]


def ask_llm(prompt, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                )
                print(f"(model: {model})")
                return response.text
            except errors.ServerError:
                wait = 2 ** attempt
                print(f"{model} busy, {wait}s baad dobara...")
                time.sleep(wait)
            except errors.ClientError as e:
                print(f"{model} nahi chala ({e.code}), agla model try kar rahe hain...")
                break
    return "Abhi koi model available nahi hai, thodi der baad try karo."


print(ask_llm("Mujhe 3 line mein bata do ki API kya hoti hai."))