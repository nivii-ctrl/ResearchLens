from __future__ import annotations
from typing import List, Dict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SearchIndex:
    """Keyword, semantic and hybrid retrieval over chunk dictionaries."""
    def __init__(self, chunks: List[Dict]):
        self.chunks = chunks
        self.texts = [c["text"] for c in chunks]
        self.tfidf = None
        self.tfidf_matrix = None
        self.model = None
        self.embeddings = None
        self.semantic_error = None
        self._build_keyword_index()

    def _build_keyword_index(self):
        if not self.texts:
            return
        self.tfidf = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=100000)
        self.tfidf_matrix = self.tfidf.fit_transform(self.texts)

    def _ensure_semantic_index(self):
        if self.embeddings is not None:
            return True
        if self.model is not None or self.semantic_error:
            return self.model is not None
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            self.embeddings = self.model.encode(
                self.texts, normalize_embeddings=True, show_progress_bar=True,
                batch_size=32
            )
            return True
        except Exception as exc:
            self.semantic_error = str(exc)
            return False

    def search(self, query: str, method="hybrid", top_k=5, semantic_weight=0.55):
        if not self.chunks or not query.strip():
            return []
        keyword_scores = cosine_similarity(
            self.tfidf.transform([query]), self.tfidf_matrix
        ).flatten()

        semantic_scores = np.zeros(len(self.chunks), dtype=float)
        semantic_ok = False
        if method in ("semantic", "hybrid"):
            semantic_ok = self._ensure_semantic_index()
            if semantic_ok:
                q = self.model.encode([query], normalize_embeddings=True)
                semantic_scores = np.dot(self.embeddings, q[0])
        if method == "keyword" or not semantic_ok:
            combined = keyword_scores
            used_method = "keyword"
        elif method == "semantic":
            combined = semantic_scores
            used_method = "semantic"
        else:
            combined = (1 - semantic_weight) * keyword_scores + semantic_weight * semantic_scores
            used_method = "hybrid"

        indices = np.argsort(combined)[::-1][:top_k]
        results = []
        for i in indices:
            item = dict(self.chunks[int(i)])
            item["score"] = float(combined[int(i)])
            item["keyword_score"] = float(keyword_scores[int(i)])
            item["semantic_score"] = float(semantic_scores[int(i)])
            item["retrieval_method"] = used_method
            results.append(item)
        return results
