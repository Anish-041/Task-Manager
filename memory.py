from sentence_transformers import SentenceTransformer
import chromadb

# Initialize embedding model
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Initialize Chroma DB
client = chromadb.Client()
collection = client.get_or_create_collection(name="task_memory")


def add_to_memory(text, metadata=None):
    embedding = embedding_model.encode(text).tolist()
    
    collection.add(
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata or {}],
        ids=[str(hash(text))]
    )


def query_memory(query, n_results=2):
    embedding = embedding_model.encode(query).tolist()
    
    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results
    )
    
    return results["documents"][0] if results["documents"] else []