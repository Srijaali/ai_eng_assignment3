# The Wandering Kettle — Assignment 03 submission

Runnable Python implementation of Parts A–D: E5/Chroma retrieval, MCP over stdio, local LLM tool calling, and an explicit iterative ReAct loop. Based on https://github.com/t-ishii66/mcp-rag-from-scratch at commit 8d5093bef59ebc7049aef1338f01428a0ecd546e. Café source documents are unchanged.

## Contents

- `src/`: retrieval, MCP server and one-shot/iterative clients.
- `steps/`: runnable baseline examples for Parts A–C.
- `data/documents/`: original seven café text documents.
- `tools/`: retrieval evaluation, protocol capture and test commands.
- `tests/`, `tests_assignment/`: original and added tests.
- `report/ASSIGNMENT_REPORT.pdf`: four-page report.
- `evidence/`: selected actual terminal output, results and challenge trace. Historical duplicate/calibration logs were removed during submission cleanup; references to those experiments in the report/guide describe previous development, not additional supplied files.
- `DEMO_PREPARATION.md`: explanation and recording guide. Its original-workspace resume commands are historical; use the portable setup below for this folder.
- `COMPLIANCE_MATRIX.md`: requirement mapping; the video remains outstanding. References to removed editable report/patch/development files are historical.

## Setup (Apple Silicon / native Ollama)

Install Python 3.12, uv and native Ollama. From this folder:

```bash
uv sync --locked --python python3.12
# Start in a separate terminal if not already running:
ollama serve
```

Then in the project terminal:

```bash
ollama pull qwen3:1.7b
ollama pull qwen3:4b-instruct-2507-q4_K_M
export OLLAMA_HOST=http://localhost:11434
export OLLAMA_MODEL=qwen3:4b-instruct-2507-q4_K_M
export RAG_DECISION_THINK=false
uv run python -m server.indexer
uv run python -m server.retrieval
```

The first run downloads the E5 embedding model and local LLM weights. No API key is required. Generated environments, models and database files are excluded from submission. The default database is `chroma_db/`; indexes must be built before the client, retrieval evaluation or assignment tests are run.

## Demonstrate Parts A–D

```bash
# A: vector search and measured baseline/section comparison
uv run python steps/01_chromadb.py
uv run python tools/evaluate_retrieval.py

# B: raw JSON-RPC, SDK and complete wire capture
uv run python steps/02_mcp_raw.py
uv run python steps/03_mcp_sdk.py
uv run python tools/capture_protocol.py

# C: original baseline, then interactive one-shot client
OLLAMA_MODEL=qwen3:1.7b uv run python steps/04_rag.py
uv run python -m client.assignment --mode one-shot
uv run python -m client.assignment --mode one-shot --suite

# D: iterative agent and exact challenge
uv run python -m client.assignment --mode react
uv run python -m client.assignment --mode react --challenge

# Tests, after both indexes are built
uv run python tools/run_checks.py
```

Verified environment: Python 3.12.4, MCP 2.0.0, ChromaDB 1.5.9, sentence-transformers 5.7.0, Torch 2.13.0, Ollama client 0.6.2/server 0.40.19. Exact dependencies are locked in uv.lock. The starter embedding remains multilingual-e5-small; the explicit Instruct LLM was selected after recorded smaller-model failures. Native Ollama enables Apple GPU inference; Docker execution was not verified.

## Recorded results and limitations

`evidence/test_results.txt` records 17 original and 46 added passing tests. Precision@3 stayed 0.40; required-fact coverage stayed 1.00; section retrieval reduced returned text by 68.8%. Five topical one-shot questions returned supported quotations; the absent EV question abstained. The exact challenge took nine loop decisions and used an extractive paragraph-ID fallback after rejecting a noncontiguous quotation. Cat permission remains unconfirmed. Source matching verifies provenance, not general semantic completeness. LLM behavior may vary between runs.

## Submission requirement still outstanding

The original assignment requires code as a Git repository, this report, and a screen-recorded video explaining Parts A–D. Supply the repository/link and add your own demo video (or its link) when uploading. No video is included in this folder. This cleaned folder contains source files for the repository; local Git history and environment caches are intentionally excluded.
