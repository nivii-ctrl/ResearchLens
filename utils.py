from __future__ import annotations
import pandas as pd

def documents_dataframe(documents):
    if not documents:
        return pd.DataFrame(columns=["Title", "Filename", "Pages", "Chunks", "Characters", "Uploaded"])
    return pd.DataFrame([
        {
            "Title": d.get("title") or "(Title unavailable)",
            "Filename": d["filename"],
            "Pages": d["page_count"],
            "Chunks": d["chunk_count"],
            "Characters": d["extracted_chars"],
            "Uploaded": d["uploaded_at"],
        } for d in documents
    ])

def results_dataframe(results):
    return pd.DataFrame([
        {
            "Rank": i + 1,
            "Document": r.get("filename"),
            "Page": r.get("page"),
            "Score": round(r.get("score", 0), 4),
            "Preview": r.get("text", "")[:260].replace("\n", " ")
        } for i, r in enumerate(results)
    ])
