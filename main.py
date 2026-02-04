import os
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from schemas import ChatRequest, ChatResponse, IngestRequest, ChatMessage
from llm import LLMClient
from memory import VectorMemory


app = FastAPI(title="Jarvis – Personal AI Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

llm_client = LLMClient()
memory = VectorMemory()


SYSTEM_PROMPT = (
    "You are a helpful, concise personal assistant for a SaaS product. "
    "Use the provided context snippets when they are relevant, but do not "
    "invent facts. If you are unsure, say so briefly."
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
async def ingest(req: IngestRequest) -> dict:
    try:
        await memory.add_memory(req.text, metadata=req.metadata or {})
    except Exception as exc:  # pragma: no cover - simple surface area
        raise HTTPException(status_code=500, detail=str(exc))
    return {"status": "stored"}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest) -> ChatResponse:
    try:
        related_snippets = await memory.search(req.message, top_k=4)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Vector search failed: {exc}")

    context_texts = [text for text, _score in related_snippets if text.strip()]
    context_block = "\n\n".join(f"- {c}" for c in context_texts) or "No extra context."

    messages: List[dict] = [{"role": "system", "content": SYSTEM_PROMPT}]

    if context_texts:
        messages.append(
            {
                "role": "system",
                "content": f"Relevant knowledge snippets:\n{context_block}",
            }
        )

    for m in req.history:
        if m.role not in ("user", "assistant"):
            continue
        messages.append({"role": m.role, "content": m.content})

    messages.append({"role": "user", "content": req.message})

    try:
        reply = await llm_client.generate(messages)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"LLM error: {exc}")

    # Store both sides of the turn as new memories.
    try:
        await memory.add_memory(f"User: {req.message}")
        await memory.add_memory(f"Assistant: {reply}")
    except Exception:
        # Memory failures should not break the conversation.
        pass

    return ChatResponse(reply=reply, used_context=context_texts)

