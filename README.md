# ResearchLens 🔬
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

## Quick start (Windows)
1. Install Python 3.10+ and Git.
2. Download/clone this repository.
3. Open a terminal in the project folder:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. Optional AI features: copy `.env.example` to `.env` and add your OpenAI API key.
5. Run:
   ```powershell
   streamlit run app.py
   ```

## macOS/Linux
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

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

## Suggested evaluation
Create a small question set from 5–10 papers. For each question, record the relevant paper/page and compare keyword, semantic, and hybrid retrieval using Precision@K and whether the top retrieved chunk is relevant. Include limitations and observations in your project report.

## GitHub upload
Create a new GitHub repository, then upload the project files or push from terminal:
```bash
git init
git add .
git commit -m "Initial ResearchLens prototype"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ResearchLens.git
git push -u origin main
```
