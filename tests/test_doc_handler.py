from langchain_core.documents import Document

from utils import doc_handler, retriever_pipeline


class SessionState(dict):
    def __getattr__(self, name):
        return self[name]

    def __setattr__(self, name, value):
        self[name] = value


class ExistingCorpusStore:
    def __init__(self):
        self.graph_loads = 0

    def corpus_stats(self):
        return {"document_count": 2, "chunk_count": 7}

    def search(self, query, k=5):
        return []

    def fetch_all_chunks(self):
        self.graph_loads += 1
        return [
            Document(
                page_content="Oracle Database supports Vector Search",
                metadata={"chunk_id": 1},
            )
        ]


def test_existing_database_corpus_initialises_fresh_session(monkeypatch):
    state = SessionState()
    store = ExistingCorpusStore()
    monkeypatch.setattr(doc_handler.st, "session_state", state)

    stats = doc_handler.refresh_corpus("reranker", store)

    assert stats == {"document_count": 2, "chunk_count": 7}
    assert state.documents_loaded is True
    assert state.corpus_document_count == 2
    assert state.corpus_chunk_count == 7
    assert state.retrieval_pipeline["store"] is store
    assert state.retrieval_pipeline["knowledge_graph"] is None
    assert store.graph_loads == 0


def test_graph_chunks_are_loaded_lazily_from_existing_corpus(monkeypatch):
    store = ExistingCorpusStore()
    state = SessionState(
        retrieval_pipeline={
            "store": store,
            "reranker": None,
            "knowledge_graph": None,
            "doc_chunks": None,
        },
        enable_graph_rag=True,
        enable_fusion=False,
        enable_hyde=False,
        enable_reranking=False,
        enable_crag=False,
        max_contexts=3,
    )
    monkeypatch.setattr(retriever_pipeline.st, "session_state", state)

    documents = retriever_pipeline.retrieve_documents(
        "Oracle", "http://ollama.invalid/api/generate", "gemma4:latest"
    )

    assert [document.metadata["chunk_id"] for document in documents] == [1]
    assert store.graph_loads == 1

    retriever_pipeline.retrieve_documents(
        "Oracle", "http://ollama.invalid/api/generate", "gemma4:latest"
    )
    assert store.graph_loads == 1
