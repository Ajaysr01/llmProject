"""Text chunking for embedding generation."""
import re
from typing import List, Dict, Any


def chunk_text(
    text: str,
    chunk_size: int = 600,
    overlap: int = 90,
    metadata: Dict[str, Any] = None,
) -> List[Dict[str, Any]]:
    """
    Split document text into overlapping chunks, preserving page markers.
    Returns list of dicts: {text, chunk_index, page_number, metadata}.
    """
    metadata = metadata or {}
    chunks = []

    # Split by page markers first
    page_pattern = re.compile(r"\[PAGE (\d+)\]")
    page_splits = page_pattern.split(text)

    if len(page_splits) > 1:
        # Interleave page numbers with text segments
        segments = []
        current_page = 1
        i = 0
        while i < len(page_splits):
            part = page_splits[i]
            if page_pattern.match(f"[PAGE {part}]") or (i > 0 and i % 2 == 1):
                try:
                    current_page = int(part)
                    i += 1
                    if i < len(page_splits):
                        segments.append({"text": page_splits[i], "page": current_page})
                except ValueError:
                    segments.append({"text": part, "page": current_page})
            else:
                segments.append({"text": part, "page": current_page})
            i += 1
    else:
        segments = [{"text": text, "page": 1}]

    chunk_index = 0
    for seg in segments:
        seg_text = seg["text"].strip()
        page_num = seg.get("page", 1)
        if not seg_text:
            continue

        words = seg_text.split()
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk_words = words[start:end]
            chunk_text_str = " ".join(chunk_words)
            if chunk_text_str.strip():
                chunks.append({
                    "text": chunk_text_str,
                    "chunk_index": chunk_index,
                    "page_number": page_num,
                    "metadata": {**metadata, "page_number": page_num, "chunk_index": chunk_index},
                })
                chunk_index += 1
            start += chunk_size - overlap
            if start >= len(words):
                break

    return chunks
