"""EXERCISE 1 (deck slides 6 to 8): chunk documents so a passage can be found, cited and deleted.

Each chunk is a dict with: id (unique, e.g. "policy-travel-v2#1"), doc_id, version, roles and text.
The text must begin with the document title. Split at blank lines first, then at sentences, so no
chunk is longer than max_chars (unless one sentence is). Nothing may be lost: the chunks together
contain every word of the document.
"""


import re
 
 
def chunk(doc: dict, max_chars: int = 600) -> list[dict]:
    """Split a document into searchable, metadata-preserving chunks."""
    title = str(doc.get("title", "")).strip()
    text = str(doc.get("text", "")).strip()
 
    paragraphs = re.split(r"\n\s*\n", text) if text else []
    chunks: list[str] = []
    current = ""
 
    def prefixed(unit: str) -> str:
        if title:
            return f"{title}\n{unit}" if unit else title
        return unit
 
    def append_current() -> None:
        nonlocal current
        if current:
            chunks.append(prefixed(current))
            current = ""
 
    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue
 
        # Sentences retain their punctuation and are never split internally.
        sentences = re.split(r"(?<=[.!?])\s+", paragraph)
 
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
 
            candidate = f"{current} {sentence}".strip() if current else sentence
 
            if current and len(prefixed(candidate)) > max_chars:
                append_current()
                current = sentence
            else:
                current = candidate
 
        # A blank-line boundary is a chunk boundary, even when the text is small.
        append_current()
 
    if not chunks and text:
        append_current()
    elif not chunks and title:
        chunks.append(prefixed(""))
 
    doc_id = str(doc["id"])
    return [
        {
            "id": f"{doc_id}#{number}",
            "doc_id": doc_id,
            "version": doc.get("version", ""),
            "roles": doc.get("roles", []),
            "text": chunk_text,
        }
        for number, chunk_text in enumerate(chunks, start=1)
    ]
