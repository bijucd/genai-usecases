Mobile Reviews RAG demo

Overview

This folder contains a small demo that performs RAG-style QA over a corpus of mobile phone reviews. It uses local Ollama models for (1) generating final, citation-backed answers (Mistral) and (2) producing text embeddings (Nomic) used for semantic search.

Repository layout (important files)

- src/rag.py            — Streamlit app + search + answer UI (reads precomputed embeddings from `embeddings_data/`)
- src/app.py            — alternate Streamlit demo that expects `data/mobile_reviews.csv` and a different RAG wrapper
- generate_embeddings.py — script that creates `embeddings_data/` (reviews.json, embeddings.csv, metadata.json) using Ollama embeddings
- scripts/generate_reviews.py — script to synthesize a CSV dataset of mobile reviews
- data/                 — sample CSV and TXT review inputs (e.g. `mobile_reviews.csv`, `mobile_reviews.txt`)
- embeddings_data/      — directory written by `generate_embeddings.py` and read by `src/rag.py`
- requirements.txt      — Python dependencies (streamlit, ollama-client, pandas, requests, etc.)

Quick start (recommended flow using embeddings_data)

1) Change to the demo folder:

```bash
cd mobile_reviews_rag
```

2) Install Ollama (Homebrew example) or follow official instructions:

```bash
brew install ollama
```

3) Pull models you plan to use. The code in this repo expects the following model identifiers by default (see files below for the constants):

- Generation model (LLM): `mistral:latest`
- Embedding model: `nomic-embed-text` (the code uses this name in `generate_embeddings.py` and `src/rag.py`)

Example pulls (adjust names if yours differ):

```bash
ollama pull mistral:latest
ollama pull nomic-embed-text
# or if you prefer the nomic path variant:
# ollama pull nomic/text-embedding-3-small
```

Tip: run `ollama list` to see the exact model identifiers you have locally and use that exact string in the commands and in the Python constants.

4) Start the Ollama server (API):

```bash
ollama serve
# server listens by default on http://localhost:11434
```

5) Install Python dependencies (use a virtualenv):

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

6) Generate embeddings (this creates `embeddings_data/`):

```bash
python generate_embeddings.py
```

This script reads `data/mobile_reviews.txt`, calls the Ollama embeddings endpoint (model name defined in `generate_embeddings.py` as `EMBEDDING_MODEL`), and writes:

- `embeddings_data/reviews.json` — input review texts
- `embeddings_data/embeddings.csv` — one embedding vector per review
- `embeddings_data/metadata.json` — basic metadata (model name, dims, count)

If the embedding model name you pulled differs from the constant in `generate_embeddings.py`, edit that file and update `EMBEDDING_MODEL` to match the output of `ollama list`.

7) Run the Streamlit app that uses the precomputed embeddings:

```bash
streamlit run src/rag.py
```

Open the UI (usually http://localhost:8501), type a question about mobile phones (e.g. "How is the battery life of Pixel 6?"), and the app will:

- Use the embedding-based similarity (via the saved embeddings) or call the embeddings endpoint for the query
- Retrieve top-K reviews
- Compose a prompt and call the Mistral model to generate a concise, citation-backed answer

Alternative demos

- `src/app.py` is a second Streamlit app that loads `data/mobile_reviews.csv` and calls a RAG wrapper. It expects a different RAG implementation (see code) and may require edits if you switch which files you want to use.

Where to change model names used by the code

- `generate_embeddings.py` uses the constant `EMBEDDING_MODEL` — change it to the exact model name returned by `ollama list` if needed.
- `src/rag.py` (the Streamlit app) and `src/rag.py` (the other variants) contain constants for generation and embedding models. Update `LLM_MODEL` and `EMBEDDING_MODEL` there to match your local model names.

Testing Ollama endpoints directly (curl)

- Generation (replace model name if different):

```bash
curl -s -X POST "http://localhost:11434/api/generate/mistral:latest" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Say hello","max_tokens":20}' | jq
```

- Embeddings (replace model name with the one you pulled):

```bash
curl -s -X POST "http://localhost:11434/api/embeddings/nomic-embed-text" \
  -H "Content-Type: application/json" \
  -d '{"input":"Hello world"}' | jq
```

Notes and troubleshooting

- If `generate_embeddings.py` fails, confirm `ollama serve` is running and that the embedding model name matches what you pulled. Use `ollama list` to verify model identifiers.
- If memory or disk constraints prevent you from pulling a model, pull only the embedding model for retrieval or use a smaller generation model.
- Some code paths in the repo use the `ollama` Python client (`import ollama`); other code uses the HTTP API via `requests`. Both are supported; the HTTP API requires `ollama serve` to be running.
- If you change model names in the code, restart the Streamlit app.

Useful commands summary

```bash
# from repo root
cd mobile_reviews_rag
# pull models
ollama pull mistral:latest
ollama pull nomic-embed-text
# start server
ollama serve
# install deps
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# generate embeddings
python generate_embeddings.py
# run the Streamlit demo
streamlit run src/rag.py
```

License and notes

This demo is for education and experimentation only. Be mindful of local resource usage and any licensing terms associated with the models you pull and run locally.
