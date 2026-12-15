"""Retrieval for the Day 2 lab. Parts marked EXERCISE are yours to write.
 
Keyword search is provided. Dense search uses the local embedding model in labs/day2/embedder.py
(it ships inside the repo; nothing is downloaded). The permission filter must
sit INSIDE search(), before ranking: a prompt that says "do not reveal" is not a control (deck slides 20 and 21).
"""
from demos.day2.fusion import rrf
from labs.day2.embedder import cosine, embed
 
 
def _words(text: str) -> set[str]:
    return set(text.lower().replace(",", " ").replace(".", " ").split())
 
 
def keyword_search(query: str, chunks: list[dict], k: int = 5) -> list[dict]:
    """Provided: rank chunks by how many query words they contain."""
    q = _words(query)
    scored = [(len(q & _words(c["text"])), c) for c in chunks]
    ranked = sorted([s for s in scored if s[0] > 0], key=lambda s: -s[0])
    return [c for _, c in ranked[:k]]
 
 
def dense_search(query: str, chunks: list[dict], k: int = 5) -> list[dict]:
    """Rank chunks by cosine similarity to the query using the local embedder."""
    if k <= 0 or not chunks:
        return []
 
    vectors = embed([query] + [chunk["text"] for chunk in chunks])
    query_vector = vectors[0]
 
    scored = [
        (cosine(query_vector, chunk_vector), chunk)
        for chunk_vector, chunk in zip(vectors[1:], chunks)
    ]
    ranked = sorted(scored, key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in ranked[:k]]
 
 
def hybrid_search(query: str, chunks: list[dict], k: int = 5) -> list[dict]:
    """Provided: fuse keyword and dense rankings with Reciprocal Rank Fusion."""
    keyword = [c["id"] for c in keyword_search(query, chunks, k)]
    dense = [c["id"] for c in dense_search(query, chunks, k)]
    by_id = {c["id"]: c for c in chunks}
    return [by_id[i] for i, _ in rrf(keyword, dense)][:k]
 
 
def search(query: str, chunks: list[dict], roles: set[str], k: int = 5) -> list[dict]:
    """Filter unauthorized chunks before applying keyword ranking."""
    allowed_chunks = [
        chunk
        for chunk in chunks
        if roles.intersection(set(chunk.get("roles", [])))
    ]
    return keyword_search(query, allowed_chunks, k)