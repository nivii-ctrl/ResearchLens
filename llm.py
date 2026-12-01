from __future__ import annotations
from typing import Optional

def ask_with_sources(question, results, api_key: Optional[str], model="gpt-4o-mini"):
    sources = "\n\n".join(
        f"[{i+1}] Source: {r.get('filename','Unknown')}, page {r.get('page','?')}\n"
        f"{r.get('text','')}"
        for i, r in enumerate(results)
    )
    if not api_key:
        return (
            "AI generation is disabled because no API key is configured. "
            "Review the retrieved evidence below and formulate an answer from it.\n\n" + sources
        )
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            temperature=0.15,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a careful scientific literature assistant. Answer only using the supplied "
                        "evidence. If the evidence is insufficient, explicitly say so. Cite source filenames "
                        "and page numbers. Distinguish findings reported by papers from your synthesis. "
                        "Do not invent sources or facts."
                    )
                },
                {"role": "user", "content": f"Question: {question}\n\nEvidence:\n{sources}"}
            ]
        )
        return response.choices[0].message.content or "No response was generated."
    except Exception as exc:
        return f"AI request failed: {exc}\n\nRetrieved evidence:\n{sources}"

def compare_with_llm(document_texts, names, api_key, model="gpt-4o-mini"):
    if not api_key:
        return None
    context = "\n\n".join(
        f"DOCUMENT {i+1}: {names[i]}\n{text[:12000]}"
        for i, text in enumerate(document_texts)
    )
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            temperature=0.2,
            messages=[
                {"role": "system", "content":
                 "Compare scientific documents using only provided text. Organize by common themes, "
                 "differences in methods, findings, limitations, and future research. Cite document names. "
                 "Do not infer details absent from the source."},
                {"role": "user", "content": context}
            ]
        )
        return response.choices[0].message.content
    except Exception as exc:
        return f"Comparison generation failed: {exc}"
