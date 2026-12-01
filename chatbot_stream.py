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
]

SYSTEM_PROMPT = "Tum ek HR manager ho jo mock interview leta hai. Ek baar mein sirf ek sawal poochho."


def stream_llm(history, retries=2):
    """Jawab ko tukdon mein print karta hai aur poora text return karta hai."""
    for model in MODELS:
        for attempt in range(retries):
            full = ""
            try:
                stream = client.models.generate_content_stream(
                    model=model,
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT
                    ),
                )
                for chunk in stream:
                    if chunk.text:
                        print(chunk.text, end="", flush=True)
                        full += chunk.text
                return full
            except errors.ServerError:
                if full:  # beech mein toota to jitna aaya wahi return
                    return full
                time.sleep(2 ** attempt)
            except errors.ClientError:
                break  # is model ko chhodo, agle pe jao
    return "Abhi koi model available nahi hai, thodi der baad try karo."


history = []
print("Streaming chatbot ready! Band karne ke liye 'exit' likho.\n")

while True:
    try:
        user_input = input("Aap: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\nBye!")
        break

    if user_input.lower() == "exit":
        print("Bye!")
        break
    if not user_input:
        continue

    history.append({"role": "user", "parts": [{"text": user_input}]})
    print("\nBot: ", end="")
    reply = stream_llm(history)
    history.append({"role": "model", "parts": [{"text": reply}]})
    print("\n")