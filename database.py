from __future__ import annotations
import sqlite3
from pathlib import Path
from typing import Iterable

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT NOT NULL,
    sha256 TEXT NOT NULL UNIQUE,
    title TEXT,
    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
    page_count INTEGER DEFAULT 0,
    extracted_chars INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    document_id INTEGER NOT NULL,
    page INTEGER NOT NULL,
    chunk_index INTEGER NOT NULL,
    text TEXT NOT NULL,
    FOREIGN KEY(document_id) REFERENCES documents(id) ON DELETE CASCADE
);
"""

class ResearchDB:
    def __init__(self, path: Path | str):
        self.path = str(path)
        self._init()

    def connect(self):
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def add_document(self, filename, sha256, title, page_count, extracted_chars, page_chunks):
        with self.connect() as conn:
            existing = conn.execute("SELECT id FROM documents WHERE sha256=?", (sha256,)).fetchone()
            if existing:
                return existing["id"], False
            cur = conn.execute(
                "INSERT INTO documents(filename,sha256,title,page_count,extracted_chars) VALUES(?,?,?,?,?)",
                (filename, sha256, title, page_count, extracted_chars)
            )
            doc_id = cur.lastrowid
            conn.executemany(
                "INSERT INTO chunks(document_id,page,chunk_index,text) VALUES(?,?,?,?)",
                [(doc_id, page, idx, txt) for page, idx, txt in page_chunks]
            )
            return doc_id, True

    def get_documents(self):
        with self.connect() as conn:
            return [dict(r) for r in conn.execute(
                "SELECT d.*, COUNT(c.id) AS chunk_count FROM documents d "
                "LEFT JOIN chunks c ON d.id=c.document_id GROUP BY d.id ORDER BY d.uploaded_at DESC"
            )]

    def get_all_chunks(self):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT c.id, c.document_id, c.page, c.chunk_index, c.text, "
                "d.filename, d.title FROM chunks c JOIN documents d ON d.id=c.document_id "
                "ORDER BY d.id, c.page, c.chunk_index"
            ).fetchall()
            return [dict(r) for r in rows]

    def get_document_chunks(self, document_id):
        with self.connect() as conn:
            rows = conn.execute(
                "SELECT c.*, d.filename, d.title FROM chunks c JOIN documents d "
                "ON d.id=c.document_id WHERE d.id=? ORDER BY c.page,c.chunk_index",
                (document_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def delete_document(self, document_id):
        with self.connect() as conn:
            conn.execute("DELETE FROM documents WHERE id=?", (document_id,))

    def clear(self):
        with self.connect() as conn:
            conn.execute("DELETE FROM chunks")
            conn.execute("DELETE FROM documents")

    def inventory_csv_rows(self):
        return self.get_documents()
