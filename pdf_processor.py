from __future__ import annotations
import hashlib
import re
import fitz

def file_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def extract_pdf(data: bytes):
    """Return metadata and page-level extracted text."""
    doc = fitz.open(stream=data, filetype="pdf")
    metadata = doc.metadata or {}
    pages = []
    total_chars = 0
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        total_chars += len(text)
        pages.append({"page": page_num, "text": text})
    title = (metadata.get("title") or "").strip()
    if not title:
        # A conservative fallback: first non-empty line from first page.
        first = next((p["text"] for p in pages if p["text"]), "")
        title = next((line.strip() for line in first.splitlines() if line.strip()), "")
    return {
        "title": title[:300],
        "page_count": len(doc),
        "extracted_chars": total_chars,
        "pages": pages,
        "is_scanned_likely": total_chars < max(80, len(doc) * 35),
    }

def chunk_text(text: str, words_per_chunk=220, overlap=45):
    words = re.findall(r"\S+", text)
    if not words:
        return []
    chunks, start = [], 0
    while start < len(words):
        end = min(start + words_per_chunk, len(words))
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = max(end - overlap, start + 1)
    return chunks

def build_page_chunks(pages):
    output = []
    for page in pages:
        for idx, chunk in enumerate(chunk_text(page["text"])):
            output.append((page["page"], idx, chunk))
    return output
