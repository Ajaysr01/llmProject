"""ChromaDB vector store management."""
from typing import List, Dict, Any, Optional
from functools import lru_cache
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings
from app.rag.embeddings import embed_texts, embed_text


COLLECTION_NAME = "infrapulse_documents"


@lru_cache(maxsize=1)
def get_chroma_client():
    """Return a persistent ChromaDB client (singleton)."""
    return chromadb.PersistentClient(
        path=settings.chroma_path,
        settings=ChromaSettings(anonymized_telemetry=False),
    )


def get_collection():
    """Get or create the main document collection."""
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_chunks(chunks: List[Dict[str, Any]], project_id: int, document_id: int, filename: str, reporting_week: Optional[str] = None):
    """Embed and store document chunks in ChromaDB."""
    if not chunks:
        return

    collection = get_collection()
    texts = [c["text"] for c in chunks]
    embeddings = embed_texts(texts)

    ids = [f"proj{project_id}_doc{document_id}_chunk{c['chunk_index']}" for c in chunks]
    metadatas = []
    for c in chunks:
        meta = {
            "project_id": str(project_id),
            "document_id": str(document_id),
            "filename": filename,
            "page_number": str(c.get("page_number", 1)),
            "chunk_index": str(c["chunk_index"]),
        }
        if reporting_week:
            meta["reporting_week"] = reporting_week
        metadatas.append(meta)

    collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)


def search_project_documents(
    query: str,
    project_id: int,
    n_results: int = 5,
    reporting_week: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Semantic search within a project's documents."""
    collection = get_collection()
    query_embedding = embed_text(query)

    where_filter: Dict[str, Any] = {"project_id": {"$eq": str(project_id)}}
    if reporting_week:
        where_filter = {
            "$and": [
                {"project_id": {"$eq": str(project_id)}},
                {"reporting_week": {"$eq": reporting_week}},
            ]
        }

    try:
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter,
            include=["documents", "metadatas", "distances"],
        )
    except Exception:
        return []

    hits = []
    if results and results["documents"]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            hits.append({
                "text": doc,
                "metadata": meta,
                "score": 1 - dist,  # cosine similarity
            })
    return hits


def delete_document_chunks(project_id: int, document_id: int):
    """Remove all chunks for a document from ChromaDB."""
    collection = get_collection()
    try:
        collection.delete(
            where={
                "$and": [
                    {"project_id": {"$eq": str(project_id)}},
                    {"document_id": {"$eq": str(document_id)}},
                ]
            }
        )
    except Exception:
        pass
