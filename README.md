Build Your Own Jarvis – Personal AI Assistant
============================================

This project is a small end‑to‑end personal AI assistant, designed to match the assignment:

- **Self‑hosted LLM** (e.g. LLaMA) accessed via a local HTTP API (Ollama by default).
- **Vector database** using **Pinecone** to store and retrieve knowledge.
- **Conversational chatbot UI** in the browser talking to a Python backend.

## Project Structure

- `backend/`
  - `main.py` – FastAPI server exposing chat endpoints.
  - `llm.py` – Wrapper around a self‑hosted LLM API.
  - `memory.py` – Pinecone vector store integration.
  - `schemas.py` – Pydantic models for request/response bodies.
  - `requirements.txt` – Python dependencies.
- `frontend/`
  - `index.html` – Single‑page web UI for the assistant.
  - `style.css` – Chat UI styling.
  - `app.js` – Frontend logic for sending/receiving messages.

## Prerequisites

- Python 3.10+ installed.
- Node.js is **not** required (frontend is plain HTML/CSS/JS).
- A running **self‑hosted LLM** endpoint. The code assumes:
  - `OLLAMA_BASE_URL=http://localhost:11434`
  - A chat‑capable model name in `LLM_MODEL` (for example, `llama3`).
- A **Pinecone** account and index:
  - `PINECONE_API_KEY`
  - `PINECONE_ENVIRONMENT`
  - `PINECONE_INDEX_NAME`

Set these as environment variables before starting the backend.

## Backend Setup and Run

From the `backend` directory (first time only):

```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Option A – Demo Mode (no external services)

This mode does **not** call a real model or Pinecone. It is enough to prove that
the full stack (frontend → FastAPI → memory → LLM wrapper) works.

```bash
cd backend
source .venv/bin/activate
uvicorn main:app --reload --port 8000
```

In this mode every answer starts with:

> `(Demo mode) You said: "..." ...`

### Option B – With a Real Self‑Hosted LLM (Ollama)

1. Install Ollama from `https://ollama.com/download`.
2. In a separate terminal, run:

   ```bash
   ollama pull llama3
   ollama serve
   ```

3. Start the backend so it talks to Ollama:

   ```bash
   cd backend
   source .venv/bin/activate
   export OLLAMA_BASE_URL=http://localhost:11434
   export LLM_MODEL=llama3
   uvicorn main:app --reload --port 8000
   ```

When Ollama is reachable, replies will no longer include the `(Demo mode)` prefix.

The API will be available at `http://localhost:8000`.

## Frontend Setup and Run

You can open the UI directly as a file, or serve it with a tiny static server.

Simplest option:

1. Open `frontend/index.html` in your browser.
2. Make sure the backend is running on `http://localhost:8000`.

If your browser blocks `fetch` from a `file://` URL, run a simple server from the project root:

```bash
python -m http.server 5500
```

Then open `http://localhost:5500/frontend/index.html`.

## How It Works (High Level)

1. The user types a message in the web UI.
2. The frontend calls `POST /chat` on the FastAPI backend.
3. The backend:
   - Encodes the user’s message using Pinecone’s embedding model.
   - Retrieves the most relevant past snippets from the Pinecone index.
   - Builds a prompt that includes both the new message and retrieved context.
   - Sends the prompt to the self‑hosted LLM.
   - Stores the new user message and assistant reply back into Pinecone as new memories.
4. The assistant’s reply is returned to the frontend and shown in the chat window.

## Notes on Academic Use

This implementation is intentionally written from scratch and kept simple.
If you use it for coursework, you are responsible for:

- Understanding every part of the code.
- Modifying and extending it to reflect your own style.
- Following your institution’s rules about AI assistance and citation.

