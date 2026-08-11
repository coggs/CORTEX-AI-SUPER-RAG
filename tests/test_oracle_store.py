from utils.oracle_store import OracleRagStore


def _row(chunk_id: int, text: str):
    return (chunk_id, 10, chunk_id, text, 1, len(text), "example.txt")


def test_weighted_rrf_combines_vector_and_oracle_text(monkeypatch):
    store = object.__new__(OracleRagStore)
    monkeypatch.setattr(store, "_vector_search", lambda query, limit: [_row(1, "a"), _row(2, "b")])
    monkeypatch.setattr(store, "_text_search", lambda query, limit: [_row(2, "b")])

    documents = store.search("oracle vectors", k=2)

    assert [document.metadata["chunk_id"] for document in documents] == [2, 1]
    assert documents[0].metadata["rrf_score"] > documents[1].metadata["rrf_score"]


def test_row_mapping_preserves_source_metadata():
    document = OracleRagStore._row_to_document(_row(7, "chunk text"))

    assert document.page_content == "chunk text"
    assert document.metadata == {
        "chunk_id": 7,
        "document_id": 10,
        "chunk_sequence": 7,
        "chunk_offset": 1,
        "chunk_length": 10,
        "source": "example.txt",
    }


def test_query_is_bounded_for_in_database_embedding():
    assert OracleRagStore._normalise_query("  question  ") == "question"
    assert len(OracleRagStore._normalise_query("x" * 5000)) == 4000


def test_corpus_stats_count_only_ready_documents_and_chunks(monkeypatch):
    store = object.__new__(OracleRagStore)
    captured = {}

    def fetch_rows(sql, **binds):
        captured["sql"] = sql
        return [(3, 21)]

    monkeypatch.setattr(store, "_fetch_rows", fetch_rows)

    assert store.corpus_stats() == {"document_count": 3, "chunk_count": 21}
    assert captured["sql"].count("ingestion_status = 'READY'") == 2


def test_fetch_all_chunks_maps_complete_ready_corpus(monkeypatch):
    store = object.__new__(OracleRagStore)
    captured = {}

    def fetch_rows(sql, **binds):
        captured["sql"] = sql
        return [_row(8, "existing database chunk")]

    monkeypatch.setattr(store, "_fetch_rows", fetch_rows)

    documents = store.fetch_all_chunks()

    assert [document.metadata["chunk_id"] for document in documents] == [8]
    assert "d.ingestion_status = 'READY'" in captured["sql"]
