
def rag_query(query: str) -> str:
    try:
        from rag.vector_store import search
    except Exception as e:
        return f"RAG backend not available: {e}"

    try:
        res = search(query)
        # Expected format from vector_store.search: dict with 'documents' key
        docs = res.get("documents")
        if not docs:
            return "RAG: no documents found."
        # docs is typically a list-of-lists (one list per query). Take first set.
        first = docs[0] if isinstance(docs, list) and docs else docs
        # If entries are objects, convert to string
        snippets = []
        for d in first:
            snippets.append(str(d))
        return "\n\n".join(snippets) if snippets else "RAG: no document text available."
    except Exception as e:
        return f"Error querying RAG store: {e}"
