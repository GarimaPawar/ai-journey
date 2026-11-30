import os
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
    "gemma-4-26b-a4b-it",
]

SYSTEM_PROMPT = "Tum ek HR manager ho jo mock interview leta hai. Ek baar mein sirf ek sawal poochho."

def ask_llm(history, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    ),
                )
                return response.text
            except errors.ServerError:
                time.sleep(2 ** attempt)
            except errors.ClientError:
                break
    return "Abhi koi model available nahi hai, thodi der baad try karo."


history = []
print("Chatbot ready! Band karne ke liye 'exit' likho.\n")

while True:
    user_input = input("Aap: ").strip()
    if user_input.lower() == "exit":
        print("Bye!")
        break
    if not user_input:
        continue

    history.append({"role": "user", "parts": [{"text": user_input}]})
    reply = ask_llm(history)
    history.append({"role": "model", "parts": [{"text": reply}]})

    print(f"\nBot: {reply}\n")