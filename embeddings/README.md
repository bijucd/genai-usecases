Mobile Embed Demo

Very small Streamlit app that generates embeddings for a provided input text using a local Ollama embedding model (nomic-embed-text).

Requirements
- Ollama installed and running (`ollama serve`)
- The embedding model pulled: `ollama pull nomic-embed-text` (or adjust the model name below)
- Python 3.10+, pip

Install

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

Run

1. Start Ollama server: `ollama serve`
2. Run Streamlit app: `streamlit run app.py`

Notes
- The app calls the Ollama HTTP embeddings endpoint. Make sure model name matches the one returned by `ollama list`.
- This demo is intentionally minimal for testing local embedding generation.
