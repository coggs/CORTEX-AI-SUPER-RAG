SELECT model_name, mining_function, algorithm
FROM user_mining_models
WHERE model_name = 'ALL_MINILM_L12_V2';

SELECT VECTOR_DIMENSION_COUNT(
         VECTOR_EMBEDDING(
           ALL_MINILM_L12_V2 USING 'Cortex RAG verification' AS DATA
         )
       ) AS embedding_dimensions,
       VECTOR_DIMENSION_FORMAT(
         VECTOR_EMBEDDING(
           ALL_MINILM_L12_V2 USING 'Cortex RAG verification' AS DATA
         )
       ) AS embedding_format
FROM dual;

SELECT object_name, object_type, status
FROM user_objects
WHERE object_name LIKE 'CORTEX_RAG%'
ORDER BY object_type, object_name;

SELECT trigger_name, status
FROM user_triggers
WHERE trigger_name = 'CORTEX_RAG_DOCUMENT_BIU_TRG';
