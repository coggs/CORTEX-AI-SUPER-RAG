<p align="center">
  <img src="assets/banner.svg" alt="Cortex RAG — Agentic Retrieval Engine 2026" width="100%"/>
</p>

<br/>

<p align="center">
  <img src="assets/demo.svg" alt="Cortex RAG in action" width="92%"/>
</p>
<p align="center">
  <sub>↑ &nbsp; what actually happens every time you send a message</sub>
</p>

<br/>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776ab?style=flat-square&logo=python&logoColor=white"/>
  &nbsp;
  <img src="https://img.shields.io/badge/Streamlit-1.30-ff4b4b?style=flat-square&logo=streamlit&logoColor=white"/>
  &nbsp;
  <img src="https://img.shields.io/badge/Ollama-network_LLM-ffb347?style=flat-square"/>
  &nbsp;
  <img src="https://img.shields.io/badge/RAG-9_techniques-8b7bff?style=flat-square"/>
  &nbsp;
  <img src="https://img.shields.io/badge/Oracle-Autonomous_AI_Database-f80000?style=flat-square"/>
  &nbsp;
  <img src="https://img.shields.io/github/stars/SaiAkhil066/DeepSeek-RAG-Chatbot?style=flat-square&color=ffb347"/>
</p>

<h3 align="center">
  Connect to your Oracle document corpus. Ask a question.<br/>
  Cortex RAG retrieves, cross-checks, reasons, and cites using Oracle AI Vector Search.<br/>
  <sub>In-database ONNX embeddings &nbsp;·&nbsp; Oracle Text &nbsp;·&nbsp; Network Ollama generation</sub>
</h3>

<br/>

<p align="center">
  <a href="https://cortex-rag-beta.vercel.app/">
    <img src="https://img.shields.io/badge/🌐%20Enterprise%20Solutions-cortex--rag--beta.vercel.app-c8f135?style=for-the-badge&labelColor=070809"/>
  </a>
</p>

<br/>

> **Open for Enterprise.**
> We build custom, production-grade RAG systems for organizations — same 9-layer pipeline, tuned to your data, your permissions, your stack. Deployed in days, not months. At a fraction of what closed-source vendors charge.
> **[→ See what we can build for you](https://cortex-rag-beta.vercel.app/)**

<br/>

---

<br/>

<h2 align="center">✦ &nbsp; Nine Techniques &nbsp; ✦</h2>

<br/>

<table>
<tr>
<td align="center" valign="top" width="33%">
<br/>
<b>🧬 &nbsp; Contextual Retrieval</b>
<br/><br/>
<sub>LLM prepends situating context to every chunk <i>before</i> indexing. Each vector carries the full document story, not just a fragment.</sub>
<br/><br/>
</td>
<td align="center" valign="top" width="33%">
<br/>
<b>🔀 &nbsp; RAG-Fusion + RRF</b>
<br/><br/>
<sub>Generates N query variants, retrieves independently for each, then merges all ranked lists via Reciprocal Rank Fusion for better recall.</sub>
<br/><br/>
</td>
<td align="center" valign="top" width="33%">
<br/>
<b>🕸️ &nbsp; GraphRAG</b>
<br/><br/>
<sub>Builds a NetworkX knowledge graph over Oracle-managed document chunks. Retrieves relational context that pure vector search would miss.</sub>
<br/><br/>
</td>
</tr>
<tr>
<td align="center" valign="top">
<br/>
<b>✅ &nbsp; Corrective RAG (CRAG)</b>
<br/><br/>
<sub>LLM grades every retrieved chunk for relevance. Noise is silently dropped before the answer is generated. The model only sees what matters.</sub>
<br/><br/>
</td>
<td align="center" valign="top">
<br/>
<b>⚡ &nbsp; Neural Reranking</b>
<br/><br/>
<sub>A Cross-Encoder (ms-marco-MiniLM) reorders all retrieval candidates by true query–passage relevance score, not just embedding similarity.</sub>
<br/><br/>
</td>
<td align="center" valign="top">
<br/>
<b>🔭 &nbsp; HyDE</b>
<br/><br/>
<sub>Generates a hypothetical answer first to expand sparse queries into a richer dense embedding space before the actual retrieval step.</sub>
<br/><br/>
</td>
</tr>
<tr>
<td align="center" valign="top">
<br/>
<b>🧠 &nbsp; Live Reasoning Panel</b>
<br/><br/>
<sub>Streams the model's <code>&lt;think&gt;</code> chain-of-thought in real time. Watch it reason through your documents before the answer appears.</sub>
<br/><br/>
</td>
<td align="center" valign="top">
<br/>
<b>💾 &nbsp; Semantic Cache</b>
<br/><br/>
<sub>Cosine-similarity cache at threshold 0.92 on query embeddings. Repeat questions skip retrieval and generation entirely — answer is instant.</sub>
<br/><br/>
</td>
<td align="center" valign="top">
<br/>
<b>💬 &nbsp; Chat Memory</b>
<br/><br/>
<sub>Full multi-turn conversation history flows into every generation call. Ask follow-ups naturally; the model remembers what you discussed.</sub>
<br/><br/>
</td>
</tr>
</table>

<br/>

---

<br/>

<h2 align="center">⟁ &nbsp; How a query flows through the system</h2>

<br/>

```
Existing Oracle corpus or optional upload (PDF / DOCX / TXT / MD)
 │
 ├── Chunk documents
 │
 └── [Contextual Retrieval ON]──► LLM enriches each chunk with surrounding context
                                         │
                                         ▼
                     ┌──────────────────────────────────┐
                     │ Oracle Text · Vector · Graph     │  ← retrieval paths
                     └──────────────────────────────────┘
                                         │
                                   Query arrives
                                         │
                         ┌───────────────┴───────────────┐
                         ▼                               ▼
                  💾 Semantic Cache?              🔀 RAG-Fusion
                  ┌── HIT → return instantly       multi-query expansion
                  │   MISS ↓                            │
                  │                              RRF merge of results
                  │                            + GraphRAG entity boost
                  │                                     │
                  │                            ⚡ Neural Rerank (CrossEncoder)
                  │                                     │
                  │                            ✅ CRAG: grade each chunk
                  │                               drop irrelevant ones
                  │                                     │
                  │                            🧠 LLM stream
                  │                               <think> panel live
                  │                                     │
                  └─────────────────────────────► Answer + Source cards
```

<br/>

---

<br/>

<h2 align="center">⚡ &nbsp; Quick Start</h2>

<br/>

**Before you begin:**

- [ ] Network-accessible [Ollama](https://ollama.com/) with `gemma4:latest`
- [ ] Oracle Autonomous AI Database wallet and application credentials
- [ ] `ALL_MINILM_L12_V2` loaded in the application schema
- [ ] Python 3.10 or higher available

<br/>

**1 &nbsp;—&nbsp; Clone**

```bash
git clone https://github.com/SaiAkhil066/CORTEX-AI-SUPER-RAG.git
cd CORTEX-AI-SUPER-RAG
```

**2 &nbsp;—&nbsp; Install**

```bash
pip install -r requirements.txt
```

> **Windows only:** if you get a `c10.dll` DLL error on first run, pin PyTorch to the stable CPU build:
> ```bash
> pip uninstall torch -y
> pip install "torch==2.1.2" --index-url https://download.pytorch.org/whl/cpu
> ```

**3 &nbsp;—&nbsp; Configure**

```dotenv
OLLAMA_API_URL=http://10.0.1.24:11434
MODEL=gemma4:latest

ORACLE_USER=CEC
ORACLE_PASSWORD=
ORACLE_DSN=cecatp26ai_high
ORACLE_WALLET_DIR=/absolute/path/to/Wallet_CECATP26AI-public
ORACLE_WALLET_PASSWORD=

ORACLE_EMBEDDING_MODEL=ALL_MINILM_L12_V2
ORACLE_EMBEDDING_DIMENSION=384
```

Apply the versioned scripts in `db/` to the application schema, then run the app

All `READY` documents already visible to the database connection are searchable as soon as a Streamlit session starts. Uploading is optional and adds documents to the shared Oracle corpus

Verify both provider connections without starting Streamlit:

```bash
.venv/bin/python -m scripts.check_connections
```

**4 &nbsp;—&nbsp; Run directly on macOS**

```bash
python -m streamlit run app.py
```

Open **http://localhost:8501**

> Use `python -m streamlit run` (not bare `streamlit run`) to ensure the correct Python environment is picked up.

<br/>

---

<br/>

<h2 align="center">🤖 &nbsp; Works with any Ollama model</h2>

<br/>

The model selector in the sidebar auto-populates from models installed on the configured Ollama server. Swap freely without changing application code.

<br/>

| Model | Params | Speed | Notes |
|---|---|---|---|
| `llama3.1:8b` | 8B | ⚡⚡⚡ | Default · best all-round balance |
| `qwen2.5:7b` | 7B | ⚡⚡⚡ | Strong on multilingual documents |
| `mistral:7b` | 7B | ⚡⚡⚡ | Fast, great for long documents |
| `llama3.1:70b` | 70B | ⚡ | Best quality when speed isn't priority |
| `qwen2.5-coder:7b` | 7B | ⚡⚡⚡ | Best for code / technical docs |

<br/>

---

<br/>

<h2 align="center">🔩 &nbsp; Tech Stack</h2>

<br/>

<table>
<tr>
<td><b>UI</b></td><td>Streamlit 1.30</td>
<td><b>LLM inference</b></td><td>Ollama (network)</td>
</tr>
<tr>
<td><b>Vector store</b></td><td>Oracle AI Vector Search</td>
<td><b>Sparse retrieval</b></td><td>Oracle Text</td>
</tr>
<tr>
<td><b>Knowledge graph</b></td><td>NetworkX</td>
<td><b>Neural reranker</b></td><td>sentence-transformers CrossEncoder</td>
</tr>
<tr>
<td><b>Embeddings</b></td><td>ALL_MINILM_L12_V2 inside Oracle</td>
<td><b>RAG orchestration</b></td><td>Python + LangChain Core</td>
</tr>
<tr>
<td><b>Document loading</b></td><td>DBMS_VECTOR_CHAIN.UTL_TO_TEXT</td>
<td><b>Supported files</b></td><td>PDF · DOCX · TXT · MD</td>
</tr>
</table>

<br/>

---

<br/>

<p align="center">
  Built with curiosity &nbsp;·&nbsp; Oracle-grounded retrieval &nbsp;·&nbsp; owned by you
  <br/><br/>
  <a href="https://www.reddit.com/user/akhilpanja/">Reddit</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/SaiAkhil066/CORTEX-AI-SUPER-RAG/issues">Issues</a>
  &nbsp;·&nbsp;
  <a href="https://github.com/SaiAkhil066/CORTEX-AI-SUPER-RAG/pulls">Pull Requests</a>
  <br/><br/>
  <sub><i>Keep embeddings beside the governed data and generation on infrastructure you control.</i></sub>
</p>

---

<p align="center">
  <b>If Cortex RAG saved you time, consider buying us a coffee ☕</b>
  <br/><br/>
  <a href="https://razorpay.me/@saiakhil">
    <img src="https://img.shields.io/badge/Support%20this%20project-Razorpay-02042B?style=for-the-badge&logo=razorpay&logoColor=3395FF"/>
  </a>
  <br/><br/>
  <sub>Every contribution keeps this project free and open-source.</sub>
</p>
