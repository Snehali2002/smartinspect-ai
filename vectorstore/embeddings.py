import os
import json
import chromadb
from chromadb.utils import embedding_functions

COLLECTION_NAME = "defect_cases"
CHROMA_PATH = "./chroma_db"

openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=os.getenv("OPENAI_API_KEY"),
    model_name="text-embedding-3-small"
)


def init_vectorstore():
    """Initialize and return a ChromaDB client + collection."""
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=openai_ef
    )
    return collection


def store_defects(collection, defects: list[dict], rca_results: list[dict]):
    """
    Embed and store defect + RCA pairs in ChromaDB for future retrieval.
    """
    if not defects:
        return

    documents = []
    metadatas = []
    ids = []

    import time
    timestamp = str(int(time.time()))

    for i, (defect, rca) in enumerate(zip(defects, rca_results)):
        doc = (
            f"Defect Type: {defect.get('defect_type', 'unknown')}. "
            f"Severity: {defect.get('severity', 'unknown')}. "
            f"Description: {defect.get('description', '')}. "
            f"Root Cause: {rca.get('root_cause', '')}. "
            f"Recommendation: {rca.get('recommendation', '')}."
        )
        documents.append(doc)
        metadatas.append({
            "defect_type": defect.get("defect_type", "unknown"),
            "severity": defect.get("severity", "unknown"),
        })
        ids.append(f"{timestamp}_{i}")

    collection.add(documents=documents, metadatas=metadatas, ids=ids)


def query_similar(query_text: str, k: int = 3) -> list[str]:
    """
    Query the vectorstore for the most similar past defect cases.
    Returns a list of document strings.
    """
    try:
        client = chromadb.PersistentClient(path=CHROMA_PATH)
        collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=openai_ef
        )
        results = collection.query(
            query_texts=[query_text],
            n_results=min(k, collection.count())
        )
        docs = results.get("documents", [[]])[0]
        return docs
    except Exception as e:
        print(f"Vectorstore query error: {e}")
        return []
