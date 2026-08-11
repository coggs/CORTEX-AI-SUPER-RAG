DECLARE
  l_column_count PLS_INTEGER;
BEGIN
  SELECT COUNT(*)
  INTO l_column_count
  FROM user_tab_columns
  WHERE table_name = 'CORTEX_RAG_CACHE'
    AND column_name = 'GENERATION_CONTEXT';

  IF l_column_count = 0 THEN
    EXECUTE IMMEDIATE q'~
      ALTER TABLE cortex_rag_cache
      ADD generation_context VARCHAR2(255) DEFAULT 'default' NOT NULL
    ~';
  END IF;
END;
/
