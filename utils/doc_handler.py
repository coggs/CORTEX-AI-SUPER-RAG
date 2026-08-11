"""Document ingestion through Autonomous AI Database."""

from __future__ import annotations

import streamlit as st

from utils.oracle_store import OracleRagStore


def refresh_corpus(reranker, store: OracleRagStore) -> dict[str, int]:
    """Refresh session metadata for the complete database-backed corpus."""
    stats = store.corpus_stats()
    st.session_state.retrieval_pipeline = {
        "store": store,
        "reranker": reranker,
        # GraphRAG remains the existing Python pipeline, but its potentially large
        # chunk set is loaded only if the user enables that retrieval path.
        "knowledge_graph": None,
        "doc_chunks": None,
    }
    st.session_state.corpus_document_count = stats["document_count"]
    st.session_state.corpus_chunk_count = stats["chunk_count"]
    st.session_state.documents_loaded = stats["chunk_count"] > 0
    return stats


def process_documents(
    uploaded_files,
    reranker,
    store: OracleRagStore,
    enable_contextual: bool = False,
) -> None:
    st.session_state.processing = True
    payloads = [(uploaded_file, uploaded_file.getvalue()) for uploaded_file in uploaded_files]
    batch_bytes = sum(len(content) for _, content in payloads)
    if batch_bytes > store.settings.max_upload_batch_bytes:
        st.error(
            f"Upload batch is {batch_bytes / 1024 / 1024:.1f} MiB; "
            "the configured maximum is 15 MiB"
        )
        st.session_state.processing = False
        return

    if enable_contextual:
        st.warning(
            "Contextual retrieval is deferred in phase 1 because database trigger "
            "ingestion performs chunking and embedding atomically"
        )

    document_ids: list[int] = []
    progress = st.progress(0.0, text="Loading documents into Autonomous AI Database…")
    try:
        for index, (uploaded_file, content) in enumerate(payloads, start=1):
            document_ids.append(
                store.upload_document(
                    filename=uploaded_file.name,
                    mime_type=uploaded_file.type or "application/octet-stream",
                    content=content,
                )
            )
            progress.progress(
                index / len(payloads),
                text=f"Processed {index}/{len(payloads)} documents",
            )

        stats = refresh_corpus(reranker, store)
        if stats["chunk_count"] == 0:
            raise RuntimeError("The database did not return any READY document chunks")

        st.session_state.uploaded_document_ids = document_ids
    except Exception as exc:
        st.error(f"Document ingestion failed: {exc}")
    finally:
        progress.empty()
        st.session_state.processing = False
