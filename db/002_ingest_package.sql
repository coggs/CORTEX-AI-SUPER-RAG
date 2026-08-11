CREATE OR REPLACE PACKAGE cortex_rag_ingest_pkg AUTHID DEFINER AS
  PROCEDURE process_document(
    p_document_id IN cortex_rag_documents.document_id%TYPE
  );
END cortex_rag_ingest_pkg;
/

CREATE OR REPLACE PACKAGE BODY cortex_rag_ingest_pkg AS
  c_max_document_bytes CONSTANT PLS_INTEGER := 15728640;

  PROCEDURE process_document(
    p_document_id IN cortex_rag_documents.document_id%TYPE
  ) IS
    l_file_size     NUMBER;
    l_chunk_count   NUMBER;
    l_error_message VARCHAR2(4000);
  BEGIN
    SELECT DBMS_LOB.GETLENGTH(file_content)
    INTO l_file_size
    FROM cortex_rag_documents
    WHERE document_id = p_document_id
    FOR UPDATE;

    IF l_file_size < 1 OR l_file_size > c_max_document_bytes THEN
      RAISE_APPLICATION_ERROR(-20001, 'Document must be between 1 byte and 15 MiB');
    END IF;

    UPDATE cortex_rag_documents
    SET ingestion_status = 'PROCESSING',
        error_message = NULL,
        updated_at = SYSTIMESTAMP
    WHERE document_id = p_document_id;

    DELETE FROM cortex_rag_chunks
    WHERE document_id = p_document_id;

    INSERT INTO cortex_rag_chunks (
      document_id,
      chunk_sequence,
      chunk_offset,
      chunk_length,
      chunk_text,
      embedding
    )
    SELECT d.document_id,
           jt.chunk_id,
           jt.chunk_offset,
           jt.chunk_length,
           jt.chunk_data,
           VECTOR_EMBEDDING(
             ALL_MINILM_L12_V2 USING jt.chunk_data AS DATA
           )
    FROM cortex_rag_documents d,
         DBMS_VECTOR_CHAIN.UTL_TO_CHUNKS(
           DBMS_VECTOR_CHAIN.UTL_TO_TEXT(d.file_content),
           JSON(d.chunk_config)
         ) c,
         JSON_TABLE(
           c.column_value,
           '$'
           COLUMNS (
             chunk_id     NUMBER         PATH '$.chunk_id',
             chunk_offset NUMBER         PATH '$.chunk_offset',
             chunk_length NUMBER         PATH '$.chunk_length',
             chunk_data   VARCHAR2(4000) PATH '$.chunk_data'
           )
         ) jt
    WHERE d.document_id = p_document_id;

    l_chunk_count := SQL%ROWCOUNT;
    IF l_chunk_count = 0 THEN
      RAISE_APPLICATION_ERROR(-20002, 'No text chunks were extracted from the document');
    END IF;

    UPDATE cortex_rag_documents
    SET ingestion_status = 'READY',
        chunk_count = l_chunk_count,
        embedding_model = 'ALL_MINILM_L12_V2',
        error_message = NULL,
        updated_at = SYSTIMESTAMP
    WHERE document_id = p_document_id;
  EXCEPTION
    WHEN OTHERS THEN
      l_error_message := SUBSTR(SQLERRM, 1, 4000);

      DELETE FROM cortex_rag_chunks
      WHERE document_id = p_document_id;

      UPDATE cortex_rag_documents
      SET ingestion_status = 'ERROR',
          chunk_count = 0,
          error_message = l_error_message,
          updated_at = SYSTIMESTAMP
      WHERE document_id = p_document_id;
  END process_document;
END cortex_rag_ingest_pkg;
/
