import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi import UploadFile, File
from pypdf import PdfReader
import time
import numpy as np

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Question(BaseModel):
    text: str


PAGE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>PDF Q&A</title>
  <script src="https://unpkg.com/react@18.3.1/umd/react.development.js"></script>
  <script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.development.js"></script>
  <script src="https://unpkg.com/@babel/standalone@7.26.4/babel.min.js"></script>
  <style>
    body { max-width: 600px; margin: 40px auto; font-family: sans-serif; }
    textarea { width: 100%; }
    .box { border: 1px solid #ccc; padding: 12px; margin-bottom: 16px; }
  </style>
</head>
<body>
  <div id="root"></div>

  <script type="text/babel">
    const { useState } = React;

    function App() {
      const [file, setFile] = useState(null);
      const [status, setStatus] = useState("");
      const [ready, setReady] = useState(false);
      const [text, setText] = useState("");
      const [answer, setAnswer] = useState("");
      const [loading, setLoading] = useState(false);

      async function upload() {
        if (!file) return;
        setStatus("Upload ho raha hai...");
        setReady(false);
        try {
          const form = new FormData();
          form.append("file", file);
          const r1 = await fetch("/upload", { method: "POST", body: form });
          if (!r1.ok) throw new Error("upload fail");
          setStatus("Index ban raha hai...");
          const r2 = await fetch("/index-pdf", { method: "POST" });
          if (!r2.ok) throw new Error("index fail");
          const d2 = await r2.json();
          setStatus("Taiyar! " + d2.chunks + " chunks bane.");
          setReady(true);
        } catch (e) {
          setStatus("Error aaya. Uvicorn terminal dekho.");
        }
      }

      async function ask() {
        setLoading(true);
        setAnswer("");
        try {
          const res = await fetch("/ask-pdf", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
          });
          const data = await res.json();
          setAnswer(data.answer);
        } catch (e) {
          setAnswer("Server se connect nahi ho paya.");
        }
        setLoading(false);
      }

      return (
        <div>
          <h2>PDF Q&A (RAG)</h2>
          <div className="box">
            <input type="file" accept=".pdf"
              onChange={(e) => setFile(e.target.files[0])} />
            <button onClick={upload} disabled={!file}>Upload</button>
            <p>{status}</p>
          </div>
          <textarea rows={3} value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="PDF ke baare mein sawal likho..." />
          <br />
          <button onClick={ask} disabled={!ready || loading || !text.trim()}>
            {loading ? "Soch raha hai..." : "Poochho"}
          </button>
          <p style={{ whiteSpace: "pre-wrap" }}>{answer}</p>
        </div>
      );
    }

    ReactDOM.createRoot(document.getElementById("root")).render(<App />);
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


@app.post("/ask")
def ask(q: Question):
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=q.text,
    )
    return {"answer": r.text}

pdf_text = "" \


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    global pdf_text
    reader = PdfReader(file.file)
    pdf_text = "\n".join(page.extract_text() or "" for page in reader.pages)
    return {"filename": file.filename, "characters": len(pdf_text)}

chunks = []
chunk_vectors = []


def embed(texts, retries=4):
    for attempt in range(retries):
        try:
            result = client.models.embed_content(
                model="gemini-embedding-001", contents=texts
            )
            return [np.array(e.values) for e in result.embeddings]
        except Exception:
            time.sleep(2 ** attempt)
    raise RuntimeError("Embedding nahi ban payi")


def make_chunks(text, size=400, overlap=50):
    out = []
    start = 0
    while start < len(text):
        out.append(text[start:start + size].strip())
        start += size - overlap
    return [c for c in out if c]


def similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


@app.post("/index-pdf")
def index_pdf():
    global chunks, chunk_vectors
    if not pdf_text.strip():
        return {"error": "Pehle PDF upload karo"}
    chunks = make_chunks(pdf_text)
    chunk_vectors = embed(chunks)
    return {"chunks": len(chunks)}


@app.post("/ask-pdf")
def ask_pdf(q: Question):
    if not chunks:
        return {"answer": "Pehle PDF upload aur index karo."}
    q_vec = embed([q.text])[0]
    scored = sorted(
        ((similarity(q_vec, v), c) for v, c in zip(chunk_vectors, chunks)),
        reverse=True,
    )
    context = "\n".join(c for _, c in scored[:2])
    prompt = f"""Neeche diye gaye hisse padho aur sawal ka jawab do.

Rules:
- Sirf diye gaye hisse se jawab do
- Agar jawab hisse mein nahi hai, to bolo: "PDF mein yeh jankari nahi hai."
- Koi number, tool ya claim khud mat banao

Hisse:
{context}

Sawal: {q.text}"""
    r = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt
    )
    return {"answer": r.text}