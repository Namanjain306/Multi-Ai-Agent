
def rag_query(query: str) -> str:
    try:
        from rag.vector_store import search
    except Exception as e:
        return f"RAG backend not available: {e}"

    try:
        docs = search(query)
        if not docs:
            return "RAG: no matching local documents found."

        snippets = []
        for doc in docs:
            snippets.append(
                f"[{doc['title']} | chunk {doc['chunk_index'] + 1} | score {doc['score']}]\n"
                f"{doc['text']}"
            )
        return "\n\n".join(snippets)
    except Exception as e:
        return f"Error querying RAG store: {e}"
