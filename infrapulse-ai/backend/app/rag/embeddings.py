"""
Embedding model wrapper using sentence-transformers.
Singleton pattern to avoid reloading the model on every request.
"""
from typing import List
from functools import lru_cache


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load and cache the sentence-transformers model."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("all-MiniLM-L6-v2")


def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of texts."""
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False, batch_size=32)
    return [emb.tolist() for emb in embeddings]


def embed_text(text: str) -> List[float]:
    """Generate embedding for a single text."""
    return embed_texts([text])[0]
