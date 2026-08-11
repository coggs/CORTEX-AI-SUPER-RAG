"""Query orchestration over Oracle retrieval and the existing advanced RAG stages."""

from __future__ import annotations

import requests
import streamlit as st

from utils.advanced_rag import generate_query_variants, reciprocal_rank_fusion, grade_document
from utils.build_graph import retrieve_from_graph


def _ensure_graph_loaded(pipeline: dict) -> None:
    """Lazily build the phase-1 NetworkX graph from the visible Oracle corpus."""
    if pipeline.get("knowledge_graph") is not None:
        return

    from utils.build_graph import build_knowledge_graph

    chunks = pipeline["store"].fetch_all_chunks()
    pipeline["doc_chunks"] = chunks
    pipeline["knowledge_graph"] = build_knowledge_graph(chunks)


def expand_query(query: str, uri: str, model: str) -> str:
    """HyDE: append a hypothetical answer to improve recall."""
    try:
        response = requests.post(
            uri,
            json={
                "model": model,
                "prompt": (
                    "Generate a concise hypothetical answer (2-3 sentences) to help "
                    f"retrieve relevant documents for: {query}"
                ),
                "stream": False,
            },
            timeout=30,
        )
        response.raise_for_status()
        expansion = response.json().get("response", "").strip()
        return f"{query}\n{expansion}" if expansion else query
    except Exception:
        return query


def retrieve_documents(query: str, uri: str, model: str, chat_history: str = ""):
    del chat_history
    pipeline = st.session_state.retrieval_pipeline
    store = pipeline["store"]

    if st.session_state.get("enable_fusion"):
        variants = generate_query_variants(query, uri, model, n=3)
        ranked_lists = []
        for variant in variants:
            try:
                ranked_lists.append(store.search(variant, k=5))
            except Exception:
                continue
        docs = reciprocal_rank_fusion(ranked_lists) if ranked_lists else []
    else:
        expanded = expand_query(query, uri, model) if st.session_state.get("enable_hyde") else query
        docs = store.search(expanded, k=5)

    if st.session_state.get("enable_graph_rag"):
        _ensure_graph_loaded(pipeline)
        graph_docs = retrieve_from_graph(
            query, pipeline["knowledge_graph"], pipeline["doc_chunks"]
        )
        existing = {document.metadata.get("chunk_id") for document in docs}
        for graph_document in graph_docs:
            chunk_id = graph_document.metadata.get("chunk_id")
            if chunk_id not in existing:
                docs.append(graph_document)
                existing.add(chunk_id)

    if st.session_state.get("enable_reranking") and pipeline.get("reranker") and docs:
        pairs = [[query, document.page_content] for document in docs]
        scores = pipeline["reranker"].predict(pairs)
        docs = [
            document
            for _, document in sorted(
                zip(scores, docs), key=lambda item: item[0], reverse=True
            )
        ]

    candidates = docs[: st.session_state.get("max_contexts", 3)]
    st.session_state._crag_status = None
    if st.session_state.get("enable_crag") and candidates:
        graded = [
            (document, grade_document(query, document.page_content, uri, model))
            for document in candidates
        ]
        relevant = [document for document, is_relevant in graded if is_relevant]
        if relevant:
            st.session_state._crag_status = ("ok", len(relevant), len(candidates))
            candidates = relevant
        else:
            st.session_state._crag_status = ("low", 0, len(candidates))
            candidates = candidates[:1]

    return candidates
