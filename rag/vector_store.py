import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


STORE_PATH = Path("rag_store.json")
CHUNK_SIZE = 700
CHUNK_OVERLAP = 120
STOP_WORDS = {
    "about",
    "after",
    "also",
    "and",
    "are",
    "for",
    "from",
    "how",
    "into",
    "that",
    "the",
    "this",
    "use",
    "used",
    "what",
    "when",
    "where",
    "which",
    "with",
    "why",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_id(title: str, text: str) -> str:
    digest = hashlib.sha1(f"{title}\n{text}".encode("utf-8")).hexdigest()
    return digest[:12]


def _read_json() -> Any:
    if not STORE_PATH.exists():
        return []

    try:
        return json.loads(STORE_PATH.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def _save_store(docs: list[dict[str, Any]]) -> None:
    STORE_PATH.write_text(
        json.dumps(docs, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def _chunk_text(text: str) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) <= CHUNK_SIZE:
        return [text] if text else []

    chunks = []
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            sentence_end = max(text.rfind(".", start, end), text.rfind("\n", start, end))
            if sentence_end > start + 250:
                end = sentence_end + 1

        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(0, end - CHUNK_OVERLAP)

    return [chunk for chunk in chunks if chunk]


def _normalize_doc(item: dict[str, Any]) -> dict[str, Any] | None:
    text = str(item.get("text") or "").strip()
    if not text:
        return None

    title = str(item.get("title") or "Untitled").strip() or "Untitled"
    doc_id = str(item.get("id") or _make_id(title, text))
    created_at = str(item.get("created_at") or _now())
    chunks = item.get("chunks")
    if not isinstance(chunks, list) or not chunks:
        chunks = _chunk_text(text)

    return {
        "id": doc_id,
        "title": title,
        "text": text,
        "chunks": [str(chunk) for chunk in chunks if str(chunk).strip()],
        "created_at": created_at,
    }


def _load_store() -> list[dict[str, Any]]:
    raw = _read_json()
    if not isinstance(raw, list):
        return []

    docs = []
    changed = False
    seen_ids = set()
    for item in raw:
        if not isinstance(item, dict):
            changed = True
            continue

        doc = _normalize_doc(item)
        if not doc:
            changed = True
            continue

        original_id = doc["id"]
        suffix = 2
        while doc["id"] in seen_ids:
            doc["id"] = f"{original_id}-{suffix}"
            suffix += 1
            changed = True

        seen_ids.add(doc["id"])
        docs.append(doc)
        changed = changed or doc != item

    if changed:
        _save_store(docs)

    return docs


def _tokens(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9]+", text.lower())
    return [word for word in words if len(word) > 2 and word not in STOP_WORDS]


def _term_counts(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for token in _tokens(text):
        counts[token] = counts.get(token, 0) + 1
    return counts


def _score(query: str, title: str, chunk: str, docs: list[dict[str, Any]]) -> float:
    query_terms = _term_counts(query)
    if not query_terms:
        return 0.0

    content_counts = _term_counts(f"{title} {chunk}")
    total_docs = max(1, len(docs))
    score = 0.0

    for term, query_count in query_terms.items():
        frequency = content_counts.get(term, 0)
        if frequency == 0:
            continue

        doc_frequency = sum(
            1 for doc in docs if term in _term_counts(f"{doc['title']} {doc['text']}")
        )
        inverse_doc_frequency = math.log((1 + total_docs) / (1 + doc_frequency)) + 1
        score += query_count * frequency * inverse_doc_frequency

    normalized_query = " ".join(_tokens(query))
    normalized_chunk = " ".join(_tokens(chunk))
    if normalized_query and normalized_query in normalized_chunk:
        score += 3.0

    title_terms = set(_tokens(title))
    score += len(set(query_terms).intersection(title_terms)) * 1.5
    return round(score, 3)


def add_text(title: str, text: str) -> dict[str, Any]:
    clean_text = str(text or "").strip()
    if not clean_text:
        raise ValueError("RAG text cannot be empty.")

    clean_title = str(title or "Untitled").strip() or "Untitled"
    docs = _load_store()
    doc = {
        "id": _make_id(clean_title, clean_text),
        "title": clean_title,
        "text": clean_text,
        "chunks": _chunk_text(clean_text),
        "created_at": _now(),
    }
    docs.append(doc)
    _save_store(docs)
    return doc


def list_documents() -> list[dict[str, Any]]:
    return [
        {
            "id": doc["id"],
            "title": doc["title"],
            "created_at": doc["created_at"],
            "chunk_count": len(doc["chunks"]),
            "text_length": len(doc["text"]),
        }
        for doc in _load_store()
    ]


def delete_document(doc_id: str) -> bool:
    docs = _load_store()
    remaining = [doc for doc in docs if doc["id"] != doc_id]
    if len(remaining) == len(docs):
        return False
    _save_store(remaining)
    return True


def stats() -> dict[str, int]:
    docs = _load_store()
    return {
        "documents": len(docs),
        "chunks": sum(len(doc["chunks"]) for doc in docs),
        "characters": sum(len(doc["text"]) for doc in docs),
    }


def search(query: str, k: int = 3) -> list[dict[str, Any]]:
    docs = _load_store()
    scored = []

    for doc in docs:
        for index, chunk in enumerate(doc["chunks"]):
            score = _score(query, doc["title"], chunk, docs)
            if score > 0:
                scored.append(
                    {
                        "id": doc["id"],
                        "title": doc["title"],
                        "chunk_index": index,
                        "text": chunk,
                        "score": score,
                    }
                )

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[: max(1, min(k, 10))]
