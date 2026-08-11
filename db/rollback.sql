-- Destructive rollback for development only
DROP TRIGGER cortex_rag_document_biu_trg;
DROP PACKAGE cortex_rag_ingest_pkg;
DROP TABLE cortex_rag_cache PURGE;
DROP TABLE cortex_rag_chunks PURGE;
DROP TABLE cortex_rag_documents PURGE;
