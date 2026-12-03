import os
import numpy as np
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-001"

with open("my_resume.txt", "r", encoding="utf-8") as f:
    text = f.read()

chunks = [c.strip() for c in text.split("\n") if c.strip()]
print(f"Total chunks: {len(chunks)}")
for i, c in enumerate(chunks):
    print(f"{i}: {c[:70]}")

def embed(texts):
    result = client.models.embed_content(model=EMBED_MODEL, contents=texts)
    return [np.array(e.values) for e in result.embeddings]

chunk_vectors = embed(chunks)
print("\nEk embedding mein numbers:", len(chunk_vectors[0]))

def similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


question = "Mere paas kaunse frontend skills hain?"
q_vec = embed([question])[0]

scores = [(similarity(q_vec, v), c) for v, c in zip(chunk_vectors, chunks)]
scores.sort(reverse=True)

print(f"\nSawal: {question}")
print("Sabse relevant 3 chunks:")
for score, c in scores[:3]:
    print(f"{score:.3f} | {c[:80]}")

