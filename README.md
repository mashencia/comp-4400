# Algebro

Calculus I LLM chat app with interactive graphs.

## Setup

From the repository root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ollama pull qwen2.5:3b
ollama create mathbot -f Modelfile
```

Keep Ollama running when using the app.

## Run

Run the backend in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Run the frontend in a second terminal:

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

Open <http://localhost:8501>.

## Swagger

Open <http://localhost:8000/docs>, expand an endpoint such as `POST /chat`, click **Try it out**, enter a request (for example `{"message": "Explain a tangent line"}`), and click **Execute**.