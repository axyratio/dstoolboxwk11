"""Document Service — read file → extract text → chunk → embed"""
import logging, io
logger = logging.getLogger(__name__)

def extract_text_from_txt(file_bytes):
    return file_bytes.decode("utf-8", errors="ignore")

def extract_text_from_pdf(file_bytes):
    try:
        import pypdf
        reader = pypdf.PdfReader(io.BytesIO(file_bytes))
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    except ImportError:
        logger.warning("[DOC] pypdf not installed"); return ""

def extract_text_from_docx(file_bytes):
    try:
        import docx
        doc = docx.Document(io.BytesIO(file_bytes))
        return "\n".join(p.text for p in doc.paragraphs)
    except ImportError:
        logger.warning("[DOC] python-docx not installed"); return ""

def extract_text(filename, file_bytes):
    ext = filename.rsplit(".", 1)[-1].lower()
    return {"txt": extract_text_from_txt, "pdf": extract_text_from_pdf,
            "docx": extract_text_from_docx}.get(ext, lambda b: "")(file_bytes)

def ingest_document(document):
    from core.rag_service import chunk_text, store_embeddings
    logger.info("[DOC] ingest doc_id=%s", document.id)
    try:
        file_bytes = document.file.read()
    except Exception as e:
        logger.error("[DOC] read error: %s", e); return 0
    raw_text = extract_text(document.file.name, file_bytes)
    if not raw_text.strip():
        logger.warning("[DOC] no text extracted"); return 0
    chunks = chunk_text(raw_text)
    store_embeddings(document, chunks)
    logger.info("[DOC] ingest done: %d chunks", len(chunks))
    return len(chunks)
