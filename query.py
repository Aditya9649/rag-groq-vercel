import os
import chromadb
import pickle

print("🔍 Initializing Sub-Second Retrieval Engine...")

DB_PATH = os.path.join(os.getcwd(), "chroma_db")
MODEL_PATH = os.path.join(os.getcwd(), "vectorizer.pkl")

# ⚡ LIGHTSPEED INITIALIZATION: Load pre-saved math rules instantly
if not os.path.exists(MODEL_PATH):
    print("❌ Error: Vectorizer cache missing. Please run ingest.py first!")
    exit()

with open(MODEL_PATH, "rb") as f:
    vectorizer = pickle.load(f)

# Connect to database instantly without reading any PDF files
db_client = chromadb.PersistentClient(path=DB_PATH)
collection = db_client.get_collection(name="master_collection")

query_text = input("\n❓ Ask your Database a question: ")

if query_text.strip():
    # Convert query into math coordinates instantly
    query_vector = vectorizer.transform([query_text]).toarray().tolist()[0]
    
    print("🖥️ Scanning database maps...")
    results = collection.query(query_embeddings=[query_vector], n_results=1)
    
    print("\n📚 EXACT PARAGRAPH LOCATED:")
    print("-" * 60)
    print(results['documents'][0][0])
    print("-" * 60)