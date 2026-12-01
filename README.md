# ResearchLens 
AI-assisted scientific literature intelligence — a Python/Streamlit MVP.

## What it does
- Upload scientific PDFs and extract text page-by-page
- Store documents and chunks locally in SQLite
- Search with keyword TF-IDF, semantic embeddings, or hybrid ranking
- Ask questions across papers with source-grounded answers (optional OpenAI API)
- Create extractive summaries without an API
- Compare retrieved papers side-by-side
- View retrieved passages with document/page citations
- Export a research library inventory to CSV

## Stack
Python, Streamlit, PyMuPDF, Pandas, SQLite, scikit-learn, Sentence Transformers, FAISS (optional acceleration), OpenAI API (optional), Plotly.


## First use
- Upload PDFs in the sidebar.
- Wait for processing.
- Use **Search & Ask** for a query.
- Switch retrieval method (keyword, semantic, hybrid).
- Open source passages to inspect supporting evidence.
- Use **Summaries** and **Paper Comparison** tabs.

## Notes
- Sentence Transformer downloads a model on first semantic-search use. This requires internet access the first time; later it may use its local cache.
- Semantic search gracefully falls back to keyword retrieval if the embedding model is unavailable.
- OpenAI API use is optional and incurs usage costs according to your account/provider.
- Scanned PDFs with no selectable text are detected and flagged. OCR is not included in this MVP.
- Answers are not guaranteed correct. Always verify cited source passages.
- The database is local (`researchlens.db`) and is excluded from Git.
- This is a portfolio prototype, not a production research system.

