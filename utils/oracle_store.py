"""Oracle Autonomous AI Database persistence and retrieval adapter."""

from __future__ import annotations

from collections.abc import Iterable
import hashlib
import json
import re
from typing import Any

from langchain_core.documents import Document
import oracledb

from utils.config import Settings


_MODEL_NAME = re.compile(r"^[A-Z][A-Z0-9_]{0,127}$")
_LEXICAL_TERM = re.compile(r"[A-Za-z0-9_]{2,}")


class OracleRagStore:
    """Small repository layer that keeps Oracle details out of Streamlit."""

    def __init__(self, settings: Settings, pool: Any | None = None):
        if not _MODEL_NAME.fullmatch(settings.oracle_embedding_model):
            raise ValueError("ORACLE_EMBEDDING_MODEL is not a valid Oracle identifier")
        if settings.oracle_embedding_dimension != 384:
            raise ValueError("ALL_MINILM_L12_V2 must use 384 dimensions")

        self.settings = settings
        self._model = settings.oracle_embedding_model
        self._pool = pool or oracledb.create_pool(
            user=settings.oracle_user,
            password=settings.oracle_password,
            dsn=settings.oracle_dsn,
            config_dir=settings.oracle_wallet_dir,
            wallet_location=settings.oracle_wallet_dir,
            wallet_password=settings.oracle_wallet_password,
            min=1,
            max=5,
            increment=1,
            ping_interval=60,
            timeout=300,
        )

    def close(self) -> None:
        self._pool.close()

    def health_check(self) -> dict[str, Any]:
        sql = f"""
            SELECT SYS_CONTEXT('USERENV', 'SERVICE_NAME'),
                   VECTOR_DIMENSION_COUNT(
                     VECTOR_EMBEDDING({self._model} USING 'health check' AS DATA)
                   )
            FROM dual
        """
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql)
                service_name, dimensions = cursor.fetchone()
        return {"service_name": service_name, "embedding_dimensions": dimensions}

    def corpus_stats(self) -> dict[str, int]:
        """Return counts for the complete READY corpus visible to this connection."""
        rows = self._fetch_rows(
            """
            SELECT
                (SELECT COUNT(*)
                   FROM cortex_rag_documents
                  WHERE ingestion_status = 'READY') AS document_count,
                (SELECT COUNT(*)
                   FROM cortex_rag_chunks c
                   JOIN cortex_rag_documents d
                     ON d.document_id = c.document_id
                  WHERE d.ingestion_status = 'READY') AS chunk_count
            FROM dual
            """
        )
        document_count, chunk_count = rows[0]
        return {
            "document_count": int(document_count),
            "chunk_count": int(chunk_count),
        }

    def upload_document(self, filename: str, mime_type: str, content: bytes) -> int:
        """Insert one source document; the database trigger performs ingestion."""
        if not content:
            raise ValueError(f"{filename} is empty")
        if len(content) > self.settings.max_upload_batch_bytes:
            raise ValueError(f"{filename} exceeds the configured 15 MB limit")

        content_hash = hashlib.sha256(content).hexdigest()
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT document_id, ingestion_status, error_message
                    FROM cortex_rag_documents
                    WHERE content_hash = :content_hash
                    """,
                    content_hash=content_hash,
                )
                existing = cursor.fetchone()
                if existing:
                    document_id, status, error_message = existing
                    if status == "ERROR":
                        raise RuntimeError(error_message or "Previous ingestion failed")
                    return int(document_id)

                document_id_var = cursor.var(oracledb.DB_TYPE_NUMBER)
                cursor.setinputsizes(file_content=oracledb.DB_TYPE_BLOB)
                cursor.execute(
                    """
                    INSERT INTO cortex_rag_documents (
                        filename, mime_type, file_size_bytes, file_content, content_hash
                    ) VALUES (
                        :filename, :mime_type, :file_size_bytes, :file_content, :content_hash
                    )
                    RETURNING document_id INTO :document_id
                    """,
                    filename=filename,
                    mime_type=mime_type or "application/octet-stream",
                    file_size_bytes=len(content),
                    file_content=content,
                    content_hash=content_hash,
                    document_id=document_id_var,
                )
                document_id = int(document_id_var.getvalue()[0])
                cursor.execute(
                    """
                    SELECT ingestion_status, error_message
                    FROM cortex_rag_documents
                    WHERE document_id = :document_id
                    """,
                    document_id=document_id,
                )
                status, error_message = cursor.fetchone()
                connection.commit()

        if status != "READY":
            raise RuntimeError(error_message or f"Document ingestion finished with status {status}")
        return document_id

    def fetch_chunks(self, document_ids: Iterable[int]) -> list[Document]:
        ids = [int(document_id) for document_id in document_ids]
        if not ids:
            return []
        binds = {f"id_{index}": value for index, value in enumerate(ids)}
        placeholders = ", ".join(f":id_{index}" for index in range(len(ids)))
        sql = f"""
            SELECT c.chunk_id, c.document_id, c.chunk_sequence, c.chunk_text,
                   c.chunk_offset, c.chunk_length, d.filename
            FROM cortex_rag_chunks c
            JOIN cortex_rag_documents d ON d.document_id = c.document_id
            WHERE c.document_id IN ({placeholders})
            ORDER BY c.document_id, c.chunk_sequence
        """
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, binds)
                return [self._row_to_document(row) for row in cursor]

    def fetch_all_chunks(self) -> list[Document]:
        """Fetch all READY chunks visible to the connection for optional GraphRAG."""
        rows = self._fetch_rows(
            """
            SELECT c.chunk_id, c.document_id, c.chunk_sequence, c.chunk_text,
                   c.chunk_offset, c.chunk_length, d.filename
            FROM cortex_rag_chunks c
            JOIN cortex_rag_documents d ON d.document_id = c.document_id
            WHERE d.ingestion_status = 'READY'
            ORDER BY c.document_id, c.chunk_sequence
            """
        )
        return [self._row_to_document(row) for row in rows]

    def search(self, query: str, k: int = 5) -> list[Document]:
        """Fuse Oracle vector and Oracle Text rankings using weighted RRF."""
        query = self._normalise_query(query)
        candidate_limit = max(k * 4, 20)
        vector_rows = self._vector_search(query, candidate_limit)
        text_rows = self._text_search(query, candidate_limit)

        scores: dict[int, float] = {}
        rows: dict[int, tuple[Any, ...]] = {}
        for weight, ranked_rows in ((0.6, vector_rows), (0.4, text_rows)):
            for rank, row in enumerate(ranked_rows, start=1):
                chunk_id = int(row[0])
                rows[chunk_id] = row
                scores[chunk_id] = scores.get(chunk_id, 0.0) + weight / (60 + rank)

        ordered_ids = sorted(scores, key=scores.get, reverse=True)[:k]
        documents = []
        for chunk_id in ordered_ids:
            document = self._row_to_document(rows[chunk_id])
            document.metadata["rrf_score"] = scores[chunk_id]
            documents.append(document)
        return documents

    def lookup_cache(
        self, query: str, threshold: float, generation_context: str
    ) -> dict[str, Any] | None:
        query = self._normalise_query(query)
        corpus_signature = self._corpus_signature()
        sql = f"""
            SELECT * FROM (
                SELECT query_text, answer, thinking, sources_json,
                       1 - VECTOR_DISTANCE(
                           query_embedding,
                           VECTOR_EMBEDDING({self._model} USING :query AS DATA),
                           COSINE
                       ) AS similarity
                FROM cortex_rag_cache
                WHERE corpus_signature = :corpus_signature
                  AND generation_context = :generation_context
                ORDER BY VECTOR_DISTANCE(
                    query_embedding,
                    VECTOR_EMBEDDING({self._model} USING :query AS DATA),
                    COSINE
                )
            )
            WHERE ROWNUM = 1
        """
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    sql,
                    query=query,
                    corpus_signature=corpus_signature,
                    generation_context=generation_context[:255],
                )
                row = cursor.fetchone()
        if not row or float(row[4]) < threshold:
            return None
        sources_value = row[3].read() if hasattr(row[3], "read") else row[3]
        return {
            "query": row[0],
            "answer": self._lob_value(row[1]),
            "thinking": self._lob_value(row[2]),
            "sources": json.loads(sources_value or "[]"),
            "similarity": float(row[4]),
        }

    def store_cache(
        self,
        query: str,
        answer: str,
        thinking: str,
        sources: list[str],
        generation_context: str,
    ) -> None:
        query = self._normalise_query(query)
        sql = f"""
            INSERT INTO cortex_rag_cache (
                query_text, query_embedding, answer, thinking, sources_json,
                corpus_signature, generation_context
            ) VALUES (
                :query,
                VECTOR_EMBEDDING({self._model} USING :query AS DATA),
                :answer,
                :thinking,
                :sources_json,
                :corpus_signature,
                :generation_context
            )
        """
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.setinputsizes(
                    answer=oracledb.DB_TYPE_CLOB,
                    thinking=oracledb.DB_TYPE_CLOB,
                    sources_json=oracledb.DB_TYPE_CLOB,
                )
                cursor.execute(
                    sql,
                    query=query,
                    answer=answer,
                    thinking=thinking,
                    sources_json=json.dumps(sources),
                    corpus_signature=self._corpus_signature(connection),
                    generation_context=generation_context[:255],
                )
            connection.commit()

    def _vector_search(self, query: str, limit: int) -> list[tuple[Any, ...]]:
        safe_limit = max(1, min(int(limit), 100))
        sql = f"""
            SELECT c.chunk_id, c.document_id, c.chunk_sequence, c.chunk_text,
                   c.chunk_offset, c.chunk_length, d.filename
            FROM cortex_rag_chunks c
            JOIN cortex_rag_documents d ON d.document_id = c.document_id
            WHERE d.ingestion_status = 'READY'
            ORDER BY VECTOR_DISTANCE(
                c.embedding,
                VECTOR_EMBEDDING({self._model} USING :query AS DATA),
                COSINE
            )
            FETCH APPROX FIRST {safe_limit} ROWS ONLY WITH TARGET ACCURACY 95
        """
        return self._fetch_rows(sql, query=query)

    def _text_search(self, query: str, limit: int) -> list[tuple[Any, ...]]:
        terms = _LEXICAL_TERM.findall(query)[:12]
        if not terms:
            return []
        text_query = " OR ".join(f"{{{term}}}" for term in terms)
        sql = """
            SELECT * FROM (
                SELECT c.chunk_id, c.document_id, c.chunk_sequence, c.chunk_text,
                       c.chunk_offset, c.chunk_length, d.filename
                FROM cortex_rag_chunks c
                JOIN cortex_rag_documents d ON d.document_id = c.document_id
                WHERE d.ingestion_status = 'READY'
                  AND CONTAINS(c.chunk_text, :text_query, 1) > 0
                ORDER BY SCORE(1) DESC
            )
            WHERE ROWNUM <= :result_limit
        """
        try:
            return self._fetch_rows(sql, text_query=text_query, result_limit=limit)
        except oracledb.DatabaseError:
            return []

    def _fetch_rows(self, sql: str, **binds: Any) -> list[tuple[Any, ...]]:
        with self._pool.acquire() as connection:
            with connection.cursor() as cursor:
                cursor.execute(sql, binds)
                return list(cursor.fetchall())

    def _corpus_signature(self, connection: Any | None = None) -> str:
        owns_connection = connection is None
        connection = connection or self._pool.acquire()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT NVL(
                        TO_CHAR(MAX(updated_at), 'YYYYMMDDHH24MISSFF6'),
                        'EMPTY'
                    )
                    FROM cortex_rag_documents
                    WHERE ingestion_status = 'READY'
                    """
                )
                return cursor.fetchone()[0]
        finally:
            if owns_connection:
                connection.close()

    @staticmethod
    def _row_to_document(row: tuple[Any, ...]) -> Document:
        return Document(
            page_content=OracleRagStore._lob_value(row[3]),
            metadata={
                "chunk_id": int(row[0]),
                "document_id": int(row[1]),
                "chunk_sequence": int(row[2]),
                "chunk_offset": int(row[4]),
                "chunk_length": int(row[5]),
                "source": row[6],
            },
        )

    @staticmethod
    def _lob_value(value: Any) -> str:
        if value is None:
            return ""
        return value.read() if hasattr(value, "read") else str(value)

    @staticmethod
    def _normalise_query(query: str) -> str:
        value = query.strip()
        if not value:
            raise ValueError("Query must not be empty")
        return value[:4000]
