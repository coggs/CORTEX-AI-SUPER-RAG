CREATE OR REPLACE TRIGGER cortex_rag_document_biu_trg
FOR INSERT OR UPDATE ON cortex_rag_documents
COMPOUND TRIGGER
  TYPE t_document_ids IS TABLE OF cortex_rag_documents.document_id%TYPE
    INDEX BY PLS_INTEGER;
  l_document_ids t_document_ids;

  BEFORE EACH ROW IS
  BEGIN
    IF INSERTING OR UPDATING('FILE_CONTENT') THEN
      :NEW.ingestion_status := 'PENDING';
      :NEW.error_message := NULL;
      :NEW.chunk_count := 0;
      :NEW.updated_at := SYSTIMESTAMP;
    END IF;
  END BEFORE EACH ROW;

  AFTER EACH ROW IS
  BEGIN
    IF INSERTING OR UPDATING('FILE_CONTENT') THEN
      l_document_ids(l_document_ids.COUNT + 1) := :NEW.document_id;
    END IF;
  END AFTER EACH ROW;

  AFTER STATEMENT IS
  BEGIN
    IF l_document_ids.COUNT > 0 THEN
      FOR i IN 1 .. l_document_ids.COUNT LOOP
        cortex_rag_ingest_pkg.process_document(l_document_ids(i));
      END LOOP;
    END IF;
  END AFTER STATEMENT;
END cortex_rag_document_biu_trg;
/
