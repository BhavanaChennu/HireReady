import os
from pathlib import Path

import chromadb
from fastapi import APIRouter, HTTPException
from openai import OpenAI

from app.llm import PROVIDERS, ask_json

router = APIRouter()
db = chromadb.PersistentClient(path=".chroma")


def embed(texts: list[str]) -> list[list[float]]:
    client = OpenAI(api_key=os.getenv("GEMINI_API_KEY"), base_url=PROVIDERS[0][1])
    model = os.getenv("EMBED_MODEL", "gemini-embedding-001")
    res = client.embeddings.create(model=model, input=texts)
    return [d.embedding for d in res.data]


def notes():
    return db.get_or_create_collection("notes", metadata={"hnsw:space": "cosine"})


@router.post("/ingest")
def ingest():
    """Index every paragraph in knowledge/. Run again after editing notes."""
    chunks = [
        (f"{f.name}#{i}", part.strip(), f.name)
        for f in Path("knowledge").glob("*.md")
        for i, part in enumerate(f.read_text(encoding="utf-8").split("\n\n"))
        if part.strip()
    ]
    if not chunks:
        raise HTTPException(400, "No notes found in knowledge/")
    ids, texts, files = map(list, zip(*chunks))
    vectors = []
    for i in range(0, len(texts), 50):
        vectors += embed(texts[i : i + 50])
    if "notes" in [c.name for c in db.list_collections()]:
        db.delete_collection("notes")
    notes().add(ids=ids, documents=texts, embeddings=vectors,
                metadatas=[{"source": f} for f in files])
    return {"chunks_indexed": len(ids)}


@router.get("/questions")
def questions(skill: str):
    if notes().count() == 0:
        raise HTTPException(400, "Run /ingest first.")
    hits = notes().query(query_embeddings=embed([skill]), n_results=3)
    context = "\n\n".join(hits["documents"][0])
    data = ask_json(
        "Write 3 interview questions with short model answers, using only the notes. "
        "If the notes do not cover the skill, return an empty list. "
        'Reply as JSON: {"questions": [{"question": "", "answer": ""}]}',
        f"SKILL: {skill}\n\nNOTES:\n{context}",
    )
    return {**data, "sources": hits["ids"][0]}
