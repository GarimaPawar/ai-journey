import os 
import time
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import errors
from pypdf import PdfReader

load_dotenv()
client = genai.Client (api_key=os.getenv ("GEMINI_API_KEY"))

EMBED_MODEL = "gemini-embedding-001"
MODELS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-2.5-flash-lite"]

def embed(texts, retries=4):
    for attempt in range(retries):
        try:
            result = client.models.embed_content(model=EMBED_MODEL, contents=texts)
            return [np.array(e.values) for e in result.embeddings]
        except Exception as e:
            print(f"Network error ({type(e).__name__}), dobara try...")
            time.sleep(2 ** attempt)
    raise RuntimeError("Embedding nahi ban payi, internet check karo.")


def similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def retrieve(question, chunks, chunk_vectors, top_k=2):
    q_vec = embed([question])[0]
    scored = [(similarity(q_vec, v), c) for v, c in zip(chunk_vectors, chunks)]
    return [c for _, c in scored[:top_k]]


def generate(prompt, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                r = client.models.generate_content(model=model, contents=prompt)
                return r.text
            except errors.ServerError:
                time.sleep(2 ** attempt)
    raise RuntimeError("Embedding nahi ban payi, internet check karo.")

def similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def retrieve(question, chunks, chunk_vectors, top_k=2):
    q_vec = embed([question])[0]
    scored = [(similarity(q_vec, v), c) for v, c in zip(chunk_vectors, chunks)]
    scored.sort(reverse=True)
    return [c for _, c in scored[:top_k]]


def generate(prompt, retries=2):
    for model in MODELS:
        for attempt in range(retries):
            try:
                r = client.models.generate_content(model=model, contents=prompt)
                return r.text
            except errors.ServerError:
                time.sleep(2 ** attempt)
            except errors.ClientError:
                break
            except Exception:
                time.sleep(2 ** attempt)
    return "Abhi jawab nahi mil paya, thodi der baad try karo."


def answer(question, chunks, chunk_vectors):
    top_chunks = retrieve(question, chunks, chunk_vectors)
    context = "\n".join(top_chunks)
    prompt = f"""Neeche diye gaye resume ke hisse padho aur sawal ka jawab do.

Rules:
- Sirf diye gaye hisse se jawab do
- Agar jawab hisse mein nahi hai, to bolo: "Resume mein yeh jankari nahi hai."
- Koi number, tool ya claim khud mat banao

Resume ke hisse:
{context}

Sawal: {question}"""
    return generate(prompt), top_chunks


reader = PdfReader("sample.pdf")
text = "\n".join(page.extract_text() or "" for page in reader.pages)
print("PDF se kitne characters mile:", len(text))


def make_chunks(text, size=400, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size].strip())
        start += size - overlap
    return [c for c in chunks if c]


chunks = make_chunks(text)
chunk_vectors = embed(chunks)
print(f"{len(chunks)} chunks ready. Band karne ke liye 'exit' likho.\n")

while True:
    question = input("Sawal: ").strip()
    if question.lower() == "exit":
        break
    if not question:
        continue
    reply, used = answer(question, chunks, chunk_vectors)
    print("\nJawab:", reply)
    print("(Is chunk se jawab bana:", used, ")\n")