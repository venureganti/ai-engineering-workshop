"""EXERCISE 1 (deck slides 6 to 8): chunk documents so a passage can be found, cited and deleted.

Each chunk is a dict with: id (unique, e.g. "policy-travel-v2#1"), doc_id, version, roles and text.
The text must begin with the document title. Split at blank lines first, then at sentences, so no
chunk is longer than max_chars (unless one sentence is). Nothing may be lost: the chunks together
contain every word of the document.
"""


def chunk(doc: dict, max_chars: int = 600) -> list[dict]:
    raise NotImplementedError("Exercise 1: implement chunk() in labs/day2/chunking.py")
