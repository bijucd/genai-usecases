import streamlit as st
import ollama
import csv
import json
from pathlib import Path

EMBEDDING_MODEL = "nomic-embed-text"
LLM_MODEL = "mistral:latest"
EMBEDDINGS_DIR = "embeddings_data"

def load_data():
    reviews_file = f"{EMBEDDINGS_DIR}/reviews.json"
    embeddings_file = f"{EMBEDDINGS_DIR}/embeddings.csv"
    metadata_file = f"{EMBEDDINGS_DIR}/metadata.json"
    
    # Load reviews
    with open(reviews_file, 'r', encoding='utf-8') as f:
        reviews = json.load(f)
    
    # Load embeddings from CSV
    embeddings = []
    with open(embeddings_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        for row in reader:
            embeddings.append([float(val) for val in row])
    
    # Load metadata
    with open(metadata_file, 'r') as f:
        metadata = json.load(f)
    
    return reviews, embeddings, metadata

def cosine_similarity(vec1, vec2):
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = sum(a * a for a in vec1) ** 0.5
    norm2 = sum(b * b for b in vec2) ** 0.5
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)

def search_reviews(query, reviews, embeddings, top_k=3):
    query_response = ollama.embeddings(
        model=EMBEDDING_MODEL,
        prompt=query
    )
    query_embedding = query_response['embedding']
    
    similarities = []
    for i, review_embedding in enumerate(embeddings):
        similarity = cosine_similarity(query_embedding, review_embedding)
        similarities.append((reviews[i], similarity))
    
    similarities.sort(key=lambda x: x[1], reverse=True)
    return similarities[:top_k]

def generate_answer(query, context):
    prompt = f"""Based on these mobile phone reviews, answer the question.

Reviews:
{context}

Question: {query}

Answer:"""
    
    response = ollama.generate(model=LLM_MODEL, prompt=prompt)
    return response['response']

def main():
    st.title("Mobile Reviews RAG")
    
    if not Path(EMBEDDINGS_DIR).exists():
        st.error("Embeddings not found. Run generate_embeddings.py first.")
        st.stop()
    
    if 'data_loaded' not in st.session_state:
        with st.spinner("Loading embeddings..."):
            reviews, embeddings, metadata = load_data()
            st.session_state.reviews = reviews
            st.session_state.embeddings = embeddings
            st.session_state.metadata = metadata
            st.session_state.data_loaded = True
    
    st.sidebar.header("Info")
    st.sidebar.write(f"Reviews: {st.session_state.metadata['num_reviews']}")
    st.sidebar.write(f"Embedding dim: {st.session_state.metadata['embedding_dim']}")
    st.sidebar.write(f"Model: {st.session_state.metadata['model']}")
    
    query = st.text_input("Ask a question about mobile phones:")
    
    if st.button("Search") and query:
        with st.spinner("Searching..."):
            results = search_reviews(
                query, 
                st.session_state.reviews, 
                st.session_state.embeddings
            )
            
            context = "\n\n".join([f"Review: {review}" for review, _ in results])
            answer = generate_answer(query, context)
            
            st.subheader("Answer")
            st.write(answer)
            
            st.subheader("Source Reviews")
            for i, (review, similarity) in enumerate(results, 1):
                st.write(f"{i}. Similarity: {similarity:.3f}")
                st.write(review)
                st.write("")

if __name__ == "__main__":
    main()
