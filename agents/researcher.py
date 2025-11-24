import requests
import json

def research(plan: str) -> str:
    url = "http://localhost:11434/api/generate"

    payload = {
        "model": "llama3",
        "prompt": f"You are a research agent. Answer the query:\n{plan}",
        "stream": False
    }

    response = requests.post(url, json=payload)
    data = response.json()

    return data["response"]
