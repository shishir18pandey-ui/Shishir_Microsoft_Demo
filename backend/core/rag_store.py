"""
RAG vector store for past incidents/postmortems.
Uses ChromaDB for semantic similarity search over incident history.
"""

import json
from pathlib import Path

import chromadb

MOCK_DATA_DIR = Path(__file__).parent.parent / "mock_data"
CHROMA_DIR = Path(__file__).parent.parent / "chroma_db"


def get_collection():
    """Get or create the incidents ChromaDB collection."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_or_create_collection(
        name="incident_history",
        metadata={"hnsw:space": "cosine"},
    )
    return collection


def build_document_text(incident: dict) -> str:
    """Convert a postmortem into a searchable document."""
    symptoms_str = ", ".join(incident.get("symptoms", []))
    tags_str = ", ".join(incident.get("tags", []))

    return (
        f"Title: {incident['title']}\n"
        f"Service: {incident['service']}\n"
        f"Severity: {incident['severity']}\n"
        f"Symptoms: {symptoms_str}\n"
        f"Root Cause: {incident['root_cause']}\n"
        f"Resolution: {incident['resolution']}\n"
        f"Lessons Learned: {incident['lessons_learned']}\n"
        f"Tags: {tags_str}"
    )


def ingest_postmortems():
    """Load postmortems from JSON and index them into ChromaDB."""
    collection = get_collection()

    existing = collection.get()
    if existing["ids"]:
        collection.delete(ids=existing["ids"])

    postmortems_path = MOCK_DATA_DIR / "postmortems.json"
    with open(postmortems_path) as f:
        postmortems = json.load(f)

    documents = []
    metadatas = []
    ids = []

    for pm in postmortems:
        doc_text = build_document_text(pm)
        documents.append(doc_text)
        metadatas.append({
            "id": pm["id"],
            "service": pm["service"],
            "severity": pm["severity"],
            "date": pm["date"],
            "title": pm["title"],
            "resolution": pm["resolution"],
            "runbook": pm.get("runbook", ""),
        })
        ids.append(pm["id"])

    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids,
    )

    return len(documents)


def search_similar_incidents(query: str, n_results: int = 3) -> list:
    """Semantic search for incidents similar to the query."""
    collection = get_collection()

    if collection.count() == 0:
        ingest_postmortems()

    results = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
    )

    incidents = []
    for i in range(len(results["ids"][0])):
        incidents.append({
            "id": results["ids"][0][i],
            "document": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "similarity_score": 1 - results["distances"][0][i],  # cosine distance → similarity
        })

    return incidents


if __name__ == "__main__":
    count = ingest_postmortems()
    print(f"Ingested {count} postmortems into ChromaDB")

    test_results = search_similar_incidents(
        "payments-service 500 errors AttributeError null reference after deploy"
    )
    print(f"\nSearch results for payment null reference:")
    for r in test_results:
        print(f"  [{r['similarity_score']:.3f}] {r['metadata']['title']}")
