def synthesize(steps, research_data, rag_answer):
    answer = "Task Steps:\n"
    for i, step in enumerate(steps):
        answer += f"{i+1}. {step}\n"

    answer += "\nResearch Result:\n" + research_data
    answer += "\n\nRAG Result:\n" + rag_answer
    answer += "\n\nFinal Conclusion: Based on the research, here is your summarized answer."

    return answer
