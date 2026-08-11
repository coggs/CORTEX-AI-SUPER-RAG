# Database installation

Run the scripts as the application schema through SQLcl:

```sql
@db/install.sql
```

The migration creates only `CORTEX_RAG_*` objects and is safe to run repeatedly

`rollback.sql` is destructive and intended only for deliberate development rollback

The ingestion trigger processes inserted or updated document BLOBs synchronously in the caller's transaction. It extracts text with `DBMS_VECTOR_CHAIN.UTL_TO_TEXT`, creates sentence-aware chunks and embeds them with the resident `ALL_MINILM_L12_V2` ONNX model
