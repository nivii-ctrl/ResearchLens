from __future__ import annotations
import re
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

def extractive_summary(text: str, max_sentences=7):
    """Select representative sentences with TF-IDF sentence scoring."""
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 35]
    if not sentences:
        return text[:1000] or "No extractable text found."
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    try:
        matrix = TfidfVectorizer(stop_words="english").fit_transform(sentences)
        scores = np.asarray(matrix.sum(axis=1)).ravel()
        chosen = sorted(np.argsort(scores)[-max_sentences:])
        return " ".join(sentences[i] for i in chosen)
    except ValueError:
        return " ".join(sentences[:max_sentences])

def structured_summary(text: str):
    return {
        "Overview": extractive_summary(text, 5),
        "Key points": extractive_summary(text, 8),
        "Text length": f"{len(text):,} characters",
    }
