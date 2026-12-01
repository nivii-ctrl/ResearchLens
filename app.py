from __future__ import annotations
import os
import hashlib
from pathlib import Path

import streamlit as st
import pandas as pd

from config import APP_NAME, APP_SUBTITLE, DB_PATH, OPENAI_API_KEY, OPENAI_MODEL
from database import ResearchDB
from pdf_processor import extract_pdf, build_page_chunks, file_sha256
from retrieval import SearchIndex
from summarizer import extractive_summary, structured_summary
from llm import ask_with_sources, compare_with_llm
from utils import documents_dataframe, results_dataframe

st.set_page_config(page_title=APP_NAME, page_icon="🔬", layout="wide")
st.title("🔬 ResearchLens")
st.caption(APP_SUBTITLE)
st.markdown(
    "Upload research papers, search across their content, compare findings, and ask questions "
    "with source passages for verification."
)

db = ResearchDB(DB_PATH)

@st.cache_data(show_spinner=False)
def get_index_for_chunks(chunks):
    return SearchIndex(chunks)

def refresh_library():
    st.session_state["library_docs"] = db.get_documents()
    st.session_state["all_chunks"] = db.get_all_chunks()
    # Force index rebuild after library changes.
    st.session_state.pop("search_index", None)

if "library_docs" not in st.session_state:
    refresh_library()

with st.sidebar:
    st.header("📚 Research Library")
    uploads = st.file_uploader(
        "Upload PDF papers", type=["pdf"], accept_multiple_files=True,
        help="Text-based PDFs are supported. Scanned image PDFs need OCR, not included in this version."
    )
    if uploads:
        for upload in uploads:
            raw = upload.getvalue()
            digest = file_sha256(raw)
            known = {d["sha256"] for d in db.get_documents()}
            if digest in known:
                st.info(f"Already in library: {upload.name}")
                continue
            try:
                with st.spinner(f"Extracting {upload.name}..."):
                    parsed = extract_pdf(raw)
                    page_chunks = build_page_chunks(parsed["pages"])
                    doc_id, inserted = db.add_document(
                        filename=upload.name,
                        sha256=digest,
                        title=parsed["title"],
                        page_count=parsed["page_count"],
                        extracted_chars=parsed["extracted_chars"],
                        page_chunks=page_chunks
                    )
                if parsed["is_scanned_likely"]:
                    st.warning(f"{upload.name}: little text detected; this may be a scanned PDF.")
                elif inserted:
                    st.success(f"Added: {upload.name} ({parsed['page_count']} pages)")
            except Exception as exc:
                st.error(f"Could not process {upload.name}: {exc}")
        refresh_library()

    docs = db.get_documents()
    st.metric("Papers in library", len(docs))
    st.metric("Text chunks", sum(d["chunk_count"] for d in docs))
    if st.button("Rebuild search index", use_container_width=True):
        st.session_state.pop("search_index", None)
        st.success("Index will rebuild on the next search.")
    if st.button("Delete entire library", use_container_width=True):
        db.clear()
        refresh_library()
        st.rerun()

docs = db.get_documents()
chunks = db.get_all_chunks()
if chunks and "search_index" not in st.session_state:
    with st.spinner("Building search index..."):
        st.session_state["search_index"] = SearchIndex(chunks)
index = st.session_state.get("search_index")

tab_ask, tab_summaries, tab_compare, tab_library, tab_eval = st.tabs(
    ["🔎 Search & Ask", "📝 Summaries", "📊 Compare Papers", "📄 Library", "🧪 Retrieval Evaluation"]
)

with tab_ask:
    st.subheader("Search your research")
    col1, col2, col3 = st.columns([3, 1, 1])
    with col1:
        query = st.text_input("Research question or search query", placeholder="e.g., How does BCC phase affect hydrogen storage?")
    with col2:
        method = st.selectbox("Retrieval", ["hybrid", "semantic", "keyword"])
    with col3:
        top_k = st.number_input("Top passages", 2, 10, 5)
    weight = st.slider("Semantic weight for hybrid retrieval", 0.0, 1.0, 0.55, 0.05)

    if st.button("Search / Ask", type="primary", disabled=not bool(chunks)):
        if query.strip():
            with st.spinner("Retrieving relevant passages..."):
                results = index.search(query, method=method, top_k=int(top_k), semantic_weight=weight)
                st.session_state["last_query"] = query
                st.session_state["last_results"] = results
                st.session_state["last_method"] = method

    if not chunks:
        st.info("Upload PDFs using the sidebar to begin.")
    elif "last_results" in st.session_state:
        results = st.session_state["last_results"]
        st.markdown("### Retrieved evidence")
        if results:
            answer = ask_with_sources(
                st.session_state["last_query"], results, OPENAI_API_KEY, OPENAI_MODEL
            )
            st.markdown(answer)
            st.markdown("### Source passages")
            for rank, result in enumerate(results, start=1):
                with st.expander(
                    f"{rank}. {result['filename']} · Page {result['page']} · "
                    f"score {result['score']:.3f}"
                ):
                    st.write(result["text"])
                    st.caption(
                        f"Keyword score: {result.get('keyword_score',0):.3f} | "
                        f"Semantic score: {result.get('semantic_score',0):.3f}"
                    )
            st.download_button(
                "Download search results CSV",
                results_dataframe(results).to_csv(index=False),
                file_name="researchlens_search_results.csv",
                mime="text/csv"
            )
        else:
            st.warning("No relevant passages found.")

with tab_summaries:
    st.subheader("Paper summaries")
    if not docs:
        st.info("Upload papers first.")
    else:
        chosen = st.selectbox(
            "Choose a paper",
            docs,
            format_func=lambda d: f"{d.get('title') or d['filename']} ({d['filename']})",
            key="summary_doc"
        )
        if st.button("Generate extractive summary"):
            doc_chunks = db.get_document_chunks(chosen["id"])
            text = "\n".join(c["text"] for c in doc_chunks)
            summary = extractive_summary(text, max_sentences=8)
            st.markdown("### Summary")
            st.write(summary)
            st.caption("Extractive summary: selected representative sentences; not an AI-generated synthesis.")
        st.markdown("#### Structured summary (extractive)")
        if st.button("Show structured summary"):
            doc_chunks = db.get_document_chunks(chosen["id"])
            text = "\n".join(c["text"] for c in doc_chunks)
            for label, content in structured_summary(text).items():
                st.markdown(f"**{label}**")
                st.write(content)

with tab_compare:
    st.subheader("Compare papers")
    if len(docs) < 2:
        st.info("Upload at least two papers to compare.")
    else:
        selected_docs = st.multiselect(
            "Select papers (up to 4)",
            docs,
            default=docs[:2],
            format_func=lambda d: d.get("title") or d["filename"],
            max_selections=4
        )
        if selected_docs:
            rows = []
            for d in selected_docs:
                doc_chunks = db.get_document_chunks(d["id"])
                text = "\n".join(c["text"] for c in doc_chunks)
                rows.append({
                    "Paper": d.get("title") or d["filename"],
                    "Filename": d["filename"],
                    "Pages": d["page_count"],
                    "Extracted characters": d["extracted_chars"],
                    "Extractive summary": extractive_summary(text, 5)
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            if OPENAI_API_KEY and st.button("Generate AI comparison"):
                with st.spinner("Comparing selected papers..."):
                    texts = [
                        "\n".join(c["text"] for c in db.get_document_chunks(d["id"]))
                        for d in selected_docs
                    ]
                    comparison = compare_with_llm(
                        texts, [d["filename"] for d in selected_docs],
                        OPENAI_API_KEY, OPENAI_MODEL
                    )
                st.markdown(comparison or "Comparison unavailable.")
            elif not OPENAI_API_KEY:
                st.caption("AI comparison requires an OpenAI API key. The table and extractive summaries work without it.")

with tab_library:
    st.subheader("Library inventory")
    df = documents_dataframe(docs)
    st.dataframe(df, use_container_width=True, hide_index=True)
    if not df.empty:
        st.download_button(
            "Export library CSV", df.to_csv(index=False),
            file_name="researchlens_library.csv", mime="text/csv"
        )
        st.markdown("#### Remove an individual paper")
        paper_to_delete = st.selectbox(
            "Select paper to remove", docs,
            format_func=lambda d: d.get("title") or d["filename"],
            key="delete_paper"
        )
        if st.button("Delete selected paper"):
            db.delete_document(paper_to_delete["id"])
            refresh_library()
            st.rerun()

with tab_eval:
    st.subheader("Retrieval evaluation helper")
    st.write(
        "Use a small manually-labelled question set to compare retrieval approaches. "
        "For each query, identify which paper/page is relevant, then record whether the "
        "retrieved top-k passages contain it."
    )
    eval_query = st.text_input("Evaluation query", key="eval_query")
    expected_doc = st.text_input("Expected relevant filename (optional)", key="expected_doc")
    eval_method = st.selectbox("Method", ["keyword", "semantic", "hybrid"], key="eval_method")
    eval_k = st.slider("K", 1, 10, 5, key="eval_k")
    if st.button("Run evaluation query", disabled=not bool(chunks)):
        eval_results = index.search(eval_query, method=eval_method, top_k=eval_k)
        found = any(expected_doc.lower() in r["filename"].lower() for r in eval_results) if expected_doc else None
        st.write({"Query": eval_query, "Method": eval_method, "K": eval_k,
                  "Expected filename": expected_doc or "Not specified",
                  "Expected document retrieved": found})
        st.dataframe(results_dataframe(eval_results), use_container_width=True, hide_index=True)
        for r in eval_results:
            with st.expander(f"{r['filename']} · Page {r['page']}"):
                st.write(r["text"])

st.markdown("---")
st.caption("ResearchLens MVP · Verify generated answers against the original papers. Not intended to replace expert review.")
