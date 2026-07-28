"""AI-powered Study Companion — run with: python app.py"""
from __future__ import annotations

import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
DATA_FILE = ROOT / "study_data.json"
DEFAULT = {"flashcards": [{"id": 1, "question": "What does HTTP stand for?", "answer": "Hypertext Transfer Protocol", "topic": "Computer Science"}], "sessions": []}

def data():
    if not DATA_FILE.exists(): DATA_FILE.write_text(json.dumps(DEFAULT, indent=2))
    return json.loads(DATA_FILE.read_text())
def save(value): DATA_FILE.write_text(json.dumps(value, indent=2))
def assistant_reply(prompt):
    """Uses OpenAI when OPENAI_API_KEY is set; otherwise gives a useful local study response."""
    key = os.getenv("OPENAI_API_KEY")
    if key:
        try:
            from openai import OpenAI
            result = OpenAI(api_key=key).responses.create(model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"), input=[{"role":"system","content":"You are a concise, encouraging study coach. Explain concepts simply, use an example, then offer one quick self-check question."},{"role":"user","content":prompt}])
            return result.output_text
        except Exception as exc: return f"AI service is unavailable ({exc}). Try again or use the offline coach."
    words = prompt.strip().split()
    topic = " ".join(words[:8]) or "this topic"
    return f"Study coach (offline): Focus on {topic}.\n\n1. Write a one-sentence definition in your own words.\n2. Add one real example and one non-example.\n3. Review it after 10 minutes, then tomorrow.\n\nSelf-check: Can you explain {topic} without looking at your notes?\n\nTip: Set OPENAI_API_KEY and install `openai` for generated explanations and tutoring."

class Handler(BaseHTTPRequestHandler):
    def respond(self, code, obj):
        raw=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",len(raw)); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/":
            raw=(ROOT/"index.html").read_bytes(); self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.send_header("Content-Length",len(raw)); self.end_headers(); self.wfile.write(raw)
        elif path=="/api/study": self.respond(200,data())
        else: self.send_error(404)
    def do_POST(self):
        try:
            raw=self.rfile.read(int(self.headers.get("Content-Length",0))); body=json.loads(raw or "{}")
            path=urlparse(self.path).path; d=data()
            if path=="/api/ask":
                prompt=str(body.get("prompt","")).strip()
                if not prompt: raise ValueError("Enter a question or topic.")
                self.respond(200,{"reply":assistant_reply(prompt)})
            elif path=="/api/flashcards":
                q,a=body.get("question"," ").strip(),body.get("answer"," ").strip()
                if not q or not a: raise ValueError("A question and answer are required.")
                card={"id":max([x["id"] for x in d["flashcards"]],default=0)+1,"question":q,"answer":a,"topic":str(body.get("topic","General")).strip() or "General"};d["flashcards"].append(card);save(d);self.respond(201,card)
            else:self.send_error(404)
        except (ValueError,json.JSONDecodeError) as e:self.respond(400,{"error":str(e)})
    def log_message(self,*args):pass
if __name__=="__main__":
    print("Study Companion: http://localhost:8001")
    ThreadingHTTPServer(("",8001),Handler).serve_forever()
