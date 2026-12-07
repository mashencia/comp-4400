import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

OLLAMA_URL = "http://localhost:11434"
MODEL = "mathbot"

app = FastAPI(title="Math to Example")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


@app.get("/health")
def health():
    try:
        r = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=5)
        r.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Ollama is not running")

    names = [m["name"] for m in r.json().get("models", [])]
    model_ready = any(n.split(":")[0] == MODEL for n in names)
    return {"status": "ok", "ollama": True, "model_ready": model_ready}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message is empty")

    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": req.message}],
        "stream": False,
    }
    try:
        r = httpx.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=120)
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Ollama is not running")

    if r.status_code == 404:
        raise HTTPException(
            status_code=503,
            detail="Model 'mathbot' not found. Run: ollama create mathbot -f Modelfile",
        )
    if r.status_code != 200:
        raise HTTPException(status_code=502, detail=f"Ollama error: {r.text}")

    return ChatResponse(reply=r.json()["message"]["content"].strip())
