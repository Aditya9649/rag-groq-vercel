import os
import shutil
import chromadb
import pickle
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer

print("🚀 Running Optimized Ingestion Pipeline...")

DB_PATH = os.path.join(os.getcwd(), "chroma_db")
DATA_DIR = os.path.join(os.getcwd(), "data")
MODEL_PATH = os.path.join(os.getcwd(), "vectorizer.pkl") # Tiny file to save math rules

# Hard reset database to prevent dimension bugs
if os.path.exists(DB_PATH):
    try: shutil.rmtree(DB_PATH)
    except: pass

db_client = chromadb.PersistentClient(path=DB_PATH)
collection = db_client.get_or_create_collection(name="master_collection", metadata={"hnsw:space": "cosine"})

raw_chunks = []

# Step-by-page scanning (RAM-safe)
if os.path.exists(DATA_DIR):
    for filename in os.listdir(DATA_DIR):
        file_path = os.path.join(DATA_DIR, filename)
        if filename.lower().endswith(".pdf"):
            print(f"📖 Streaming heavy PDF: {filename}...")
            reader = PdfReader(file_path)
            for page_num, page in enumerate(reader.pages):
                text = page.extract_text()
                if text and text.strip():
                    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
                    for p in paragraphs:
                        raw_chunks.append(f"[{filename} - Page {page_num + 1}] {p}")

if not raw_chunks:
    print("❌ No files found inside /data folder.")
else:
    print(f"🧮 Fitting vector vocabulary space for {len(raw_chunks)} chunks...")
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(raw_chunks).toarray()
    
    # 🔥 CACHE OPTIMIZATION: Save the vocabulary rules to a tiny file on disk
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(vectorizer, f)
    print("💾 Vectorizer configuration safely cached to disk.")

    collection.add(
        embeddings=tfidf_matrix.tolist(),
        documents=raw_chunks,
        ids=[f"id_{i}" for i in range(len(raw_chunks))]
    )
    print(f"🎉 SUCCESS! Database ready. Dimensions: {len(tfidf_matrix[0])}")