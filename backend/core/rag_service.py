"""RAG Service — embed → retrieve → prompt → LLM"""
import logging
import json
import numpy as np
import ollama
from django.conf import settings

logger = logging.getLogger(__name__)

OLLAMA_HOST        = getattr(settings, "OLLAMA_HOST",           "http://localhost:11434")
OLLAMA_MODEL       = getattr(settings, "OLLAMA_CHAT_MODEL",     "scb10x/llama3.1-typhoon2-8b-instruct")
OLLAMA_EMBED_MODEL = getattr(settings, "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text")
TOP_K              = getattr(settings, "RAG_TOP_K",              5)
SYSTEM_PROMPT      = getattr(settings, "RAG_SYSTEM_PROMPT",
    "คุณคือผู้ช่วย AI สำหรับระบบจัดการกิจกรรมวิ่ง Rally "
    "ตอบคำถามโดยใช้ข้อมูลที่ให้มา ถ้าไม่มีข้อมูลในฐานข้อมูลให้บอกตามตรง")


def _client():
    """สร้าง Ollama client ชี้ไปที่ OLLAMA_HOST"""
    return ollama.Client(host=OLLAMA_HOST)


def embed_text(text: str) -> list:
    """แปลง text → vector"""
    logger.debug("[RAG] embed_text len=%d host=%s", len(text), OLLAMA_HOST)
    resp = _client().embeddings(model=OLLAMA_EMBED_MODEL, prompt=text)
    return resp["embedding"]


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """ตัด text เป็น chunk"""
    if not text:
        return []
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + chunk_size])
        start += chunk_size - overlap
    logger.debug("[RAG] chunk_text: %d chunks", len(chunks))
    return chunks


def store_embeddings(document, chunks: list) -> list:
    """Embed แต่ละ chunk แล้วบันทึกลง DB"""
    from documents.models import Embedding
    saved = []
    for idx, chunk in enumerate(chunks):
        vector = embed_text(chunk)
        emb = Embedding.objects.create(
            document=document,
            chunk_text=chunk,
            chunk_index=idx,
            vector_json=json.dumps(vector),
        )
        saved.append(emb)
        logger.debug("[RAG] stored chunk=%d doc=%s", idx, document.id)
    return saved


def cosine_similarity(a: list, b: list) -> float:
    """คำนวณ cosine similarity"""
    va, vb = np.array(a), np.array(b)
    denom = np.linalg.norm(va) * np.linalg.norm(vb)
    return float(np.dot(va, vb) / denom) if denom else 0.0


def retrieve_top_k(query_vector: list, top_k: int = TOP_K) -> list:
    """ค้นหา chunk ที่ใกล้เคียงที่สุด"""
    from documents.models import Embedding
    scored = []
    for emb in Embedding.objects.select_related("document").all():
        try:
            score = cosine_similarity(query_vector, json.loads(emb.vector_json))
            scored.append({
                "score":      score,
                "chunk_text": emb.chunk_text,
                "doc_title":  emb.document.title or emb.document.file.name,
                "doc_id":     emb.document.id,
            })
        except Exception as e:
            logger.warning("[RAG] skip emb id=%s err=%s", emb.id, e)
    scored.sort(key=lambda x: x["score"], reverse=True)
    logger.debug("[RAG] retrieve_top_k: returning %d", min(top_k, len(scored)))
    return scored[:top_k]


def build_rag_prompt(question: str, chunks: list) -> str:
    """สร้าง prompt รวม context"""
    context = "\n\n".join(
        f"[{i+1}] (จาก: {c['doc_title']})\n{c['chunk_text']}"
        for i, c in enumerate(chunks)
    ) or "ไม่มีข้อมูลในฐานข้อมูล"
    return f"ข้อมูลอ้างอิง:\n{context}\n\nคำถาม: {question}\n\nคำตอบ:"


def call_ollama(prompt: str, history: list = None) -> str:
    """เรียก LLM ผ่าน Ollama"""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history)
    messages.append({"role": "user", "content": prompt})
    logger.debug("[RAG] call_ollama model=%s msgs=%d", OLLAMA_MODEL, len(messages))
    resp = _client().chat(model=OLLAMA_MODEL, messages=messages)
    return resp.message.content


def rag_answer(question: str, history: list = None) -> dict:
    """Pipeline หลัก: embed → retrieve → prompt → LLM"""
    logger.info("[RAG] question='%s'", question[:80])
    query_vector = embed_text(question)
    chunks       = retrieve_top_k(query_vector)
    prompt       = build_rag_prompt(question, chunks)
    answer       = call_ollama(prompt, history=history)
    sources = [
        {"doc_id": c["doc_id"], "doc_title": c["doc_title"], "score": round(c["score"], 4)}
        for c in chunks
    ]
    return {"answer": answer, "sources": sources}
