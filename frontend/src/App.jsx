import { useState } from "react";



export default function App(){
  const[text, setText] = useState("");
  const[answer, setAnswer] = useState("");
  const[loading, setLoading] = useState(false);

  async function ask() {
    setLoading(true);
    setAnswer("");
    try {
      const res = await fetch("http://127.0.0.1:8000/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),

    });
    const data = await res.json();
    setAnswer(data.answer);
  } catch {
    setAnswer("Server se connect nahi ho paya.");
  }
  setLoading(false);
  }

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", fontFamily: "sans-serof"}}>
      <h2>AI JOURNEY</h2>
      <textarea
      value={text}
      onChange={(e) => setText(e.target.value)}
      rows={4}
      style={{ width: "100%"}}
      placeholder="Apna sawal likho..."
      />
      <button onClick={ask} disabled={loadng || !text.trim()}>
        {loading ? "Soch raha hai..." : "Pooccho"}
      </button>
      <p style={{ whiteSpace: "pre-wrap"}}>{answer}</p>
    </div>
  );
}