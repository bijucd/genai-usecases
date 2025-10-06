import ollama
import csv
import json
from pathlib import Path

EMBEDDING_MODEL = "nomic-embed-text"
INPUT_FILE = "data/mobile_reviews.txt"
OUTPUT_DIR = "embeddings_data"

def load_reviews(file_path):
    print(f"Loading reviews from {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        reviews = [line.strip() for line in f if line.strip()]
    print(f"Loaded {len(reviews)} reviews")
    return reviews

def generate_embeddings(reviews):
    print(f"Generating embeddings using {EMBEDDING_MODEL}...")
    embeddings = []
    
    for i, review in enumerate(reviews, 1):
        try:
            response = ollama.embeddings(
                model=EMBEDDING_MODEL,
                prompt=review
            )
            embeddings.append(response['embedding'])
            print(f"Processed {i}/{len(reviews)} reviews", end='\r')
        except Exception as e:
            print(f"\nError on review {i}: {e}")
            return None
    
    print(f"\nGenerated {len(embeddings)} embeddings")
    return embeddings

def save_data(reviews, embeddings, output_dir):
    Path(output_dir).mkdir(exist_ok=True)
    
    print(f"Saving to {output_dir}...")
    
    # Save reviews as JSON
    reviews_file = f"{output_dir}/reviews.json"
    with open(reviews_file, 'w', encoding='utf-8') as f:
        json.dump(reviews, f, indent=2, ensure_ascii=False)
    print(f"Saved reviews to {reviews_file}")
    
    # Save embeddings as CSV
    embeddings_file = f"{output_dir}/embeddings.csv"
    with open(embeddings_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        for embedding in embeddings:
            writer.writerow(embedding)
    print(f"Saved embeddings to {embeddings_file}")
    
    # Save metadata
    metadata = {
        "model": EMBEDDING_MODEL,
        "num_reviews": len(reviews),
        "embedding_dim": len(embeddings[0])
    }
    metadata_file = f"{output_dir}/metadata.json"
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"Saved metadata to {metadata_file}")
    
    print(f"Done! All files saved to {output_dir}/")

def main():
    if not Path(INPUT_FILE).exists():
        print(f"Error: {INPUT_FILE} not found!")
        return
    
    reviews = load_reviews(INPUT_FILE)
    if not reviews:
        print("No reviews found!")
        return
    
    embeddings = generate_embeddings(reviews)
    if embeddings is None:
        print("Failed to generate embeddings!")
        return
    
    save_data(reviews, embeddings, OUTPUT_DIR)
    print("\nYou can now run rag_qa.py")

if __name__ == "__main__":
    main()
