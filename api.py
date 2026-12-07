import os
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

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
  <title>AI Journey</title>
  <style>
    body { max-width: 600px; margin: 40px auto; font-family: sans-serif; }
    textarea { width: 100%; }
    #answer { white-space: pre-wrap; margin-top: 16px; }
  </style>
</head>
<body>
  <h2>AI Journey</h2>
  <textarea id="q" rows="4" placeholder="Apna sawal likho..."></textarea>
  <br>
  <button id="btn" onclick="ask()">Poochho</button>
  <p id="answer"></p>

  <script>
    async function ask() {
      const q = document.getElementById("q").value.trim();
      const out = document.getElementById("answer");
      const btn = document.getElementById("btn");
      if (!q) return;
      btn.disabled = true;
      out.textContent = "Soch raha hai...";
      try {
        const res = await fetch("/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: q }),
        });
        const data = await res.json();
        out.textContent = data.answer || "Jawab nahi mila.";
      } catch (e) {
        out.textContent = "Server se connect nahi ho paya.";
      }
      btn.disabled = false;
    }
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