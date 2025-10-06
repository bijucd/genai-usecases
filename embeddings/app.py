import streamlit as st
import requests
import json

OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text"

st.title("Embeddings Generator - Ollama")

text = st.text_area("Input text to embed", value="Type or paste text here to generate an embedding.")

if st.button("Generate Embedding"):
    if not text.strip():
        st.warning("Please enter some text first")
    else:
        with st.spinner("Calling Ollama embeddings endpoint..."):
            try:
                resp = requests.post(
                    f"{OLLAMA_URL}/api/embed",
                    json={
                        "model": EMBEDDING_MODEL,
                        "input": text
                    },
                    timeout=20
                )
                resp.raise_for_status()
                data = resp.json()
                
                embedding = data.get('embeddings', [])[0] if data.get('embeddings') else None
                
                if embedding is None:
                    st.error(f"No embedding found in response: {data}")
                else:
                    st.success("Embedding generated")
                    st.write(f"Dimension: {len(embedding)}")
                    st.write("First 10 values:")
                    st.json(embedding[:10])
                    
            except requests.exceptions.RequestException as e:
                st.error(f"Error calling Ollama: {e}")
            except Exception as e:
                st.error(f"Unexpected error: {e}")
