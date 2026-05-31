from mcp.tools.rag_search import rag_query


def research(plan: str) -> str:
    rag_context = rag_query(plan)

    if "no matching local documents" in rag_context.lower():
        return (
            f"Plan: {plan}\n\n"
            "Local RAG Context: No matching documents found yet.\n\n"
            "Note: Add notes/documents from the UI to make answers more specific."
        )

    return f"Plan: {plan}\n\nLocal RAG Context:\n{rag_context}"
