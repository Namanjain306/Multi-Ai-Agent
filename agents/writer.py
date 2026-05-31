def write(research_text: str) -> str:
    if "No matching documents found yet" in research_text:
        return (
            "I could not find a matching answer in the local RAG store yet.\n\n"
            f"{research_text}\n\n"
            "Add a document/note in the RAG panel, then ask again."
        )

    return (
        "Answer based on local RAG sources:\n\n"
        f"{research_text}\n\n"
        "Use the cited chunks above as the source trail for this answer."
    )
