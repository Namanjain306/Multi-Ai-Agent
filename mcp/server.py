from pathlib import Path
from typing import Any
from urllib.parse import parse_qs

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents.memory import Memory
from graph.workflow import graph
from mcp.tools.calculator import calc
from rag.vector_store import add_text, delete_document, list_documents, search, stats


ROOT_DIR = Path(__file__).resolve().parents[1]
UI_DIR = ROOT_DIR / "ui"
memory = Memory()

app = FastAPI(title="Agent AI MCP + RAG Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if UI_DIR.exists():
    app.mount("/static", StaticFiles(directory=UI_DIR), name="static")


def _escape(value: Any) -> str:
    return (
        str(value or "")
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_page(
    plan: str = "Waiting for a question.",
    research: str = "Add RAG notes for better answers.",
    answer: str = "Your answer will appear here.",
    rag_status: str = "No note saved yet.",
    search_results: str = "Search results will appear here.",
) -> HTMLResponse:
    template = (UI_DIR / "index.html").read_text(encoding="utf-8")
    html = (
        template.replace("{{ plan }}", _escape(plan))
        .replace("{{ research }}", _escape(research))
        .replace("{{ answer }}", _escape(answer))
        .replace("{{ rag_status }}", _escape(rag_status))
        .replace("{{ search_results }}", _escape(search_results))
    )
    return HTMLResponse(html)


async def _form_data(request: Request) -> dict[str, str]:
    body = (await request.body()).decode("utf-8")
    parsed = parse_qs(body, keep_blank_values=True)
    return {key: values[0] if values else "" for key, values in parsed.items()}


class AskRequest(BaseModel):
    query: str
    top_k: int = 3


class RagAddRequest(BaseModel):
    title: str = "Untitled"
    text: str


class CalculateRequest(BaseModel):
    expression: str


def _sources(query: str, top_k: int = 3) -> list[dict[str, Any]]:
    return search(query, k=top_k)


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return render_page()


@app.post("/ask", response_class=HTMLResponse)
async def ask_page(request: Request) -> HTMLResponse:
    form = await _form_data(request)
    query = form.get("query", "").strip()
    if not query:
        return render_page(answer="Query is required.")

    result = graph.invoke({"user": query})
    return render_page(
        plan=result.get("plan") or "",
        research=result.get("research") or "",
        answer=result.get("answer") or "",
    )


@app.post("/rag/add", response_class=HTMLResponse)
async def rag_add_page(request: Request) -> HTMLResponse:
    form = await _form_data(request)
    try:
        doc = add_text(form.get("title") or "Untitled", form.get("text") or "")
        status = f"Saved: {doc['title']}"
    except ValueError as exc:
        status = str(exc)

    return render_page(rag_status=status)


@app.post("/rag/search", response_class=HTMLResponse)
async def rag_search_page(request: Request) -> HTMLResponse:
    form = await _form_data(request)
    query = form.get("query", "").strip()
    results = search(query) if query else []
    if not results:
        rendered = "No matching local notes found."
    else:
        rendered = "\n\n".join(
            f"[{item['title']} | score {item['score']}]\n{item['text']}"
            for item in results
        )

    return render_page(search_results=rendered)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "agent-ai-mcp-rag"}


@app.get("/api/tools")
def tools() -> dict[str, list[str]]:
    return {
        "tools": [
            "ask",
            "rag_add",
            "rag_search",
            "rag_docs",
            "rag_delete",
            "rag_stats",
            "memory_get",
            "memory_list",
            "calculator",
        ]
    }


@app.post("/api/ask")
def ask(payload: AskRequest) -> dict[str, Any]:
    query = payload.query.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Query is required.")

    result = graph.invoke({"user": query})
    return {
        "query": query,
        "plan": result.get("plan"),
        "research": result.get("research"),
        "answer": result.get("answer"),
        "sources": _sources(query, payload.top_k),
    }


@app.post("/api/rag/add")
def rag_add(payload: RagAddRequest) -> dict[str, Any]:
    try:
        doc = add_text(payload.title, payload.text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"status": "saved", "document": doc}


@app.get("/api/rag/search")
def rag_search(query: str, k: int = 3) -> dict[str, Any]:
    return {"query": query, "results": search(query, k=k)}


@app.get("/api/rag/docs")
def rag_docs() -> dict[str, Any]:
    return {"documents": list_documents()}


@app.get("/api/rag/stats")
def rag_stats() -> dict[str, Any]:
    return stats()


@app.delete("/api/rag/docs/{doc_id}")
def rag_delete(doc_id: str) -> dict[str, str]:
    if not delete_document(doc_id):
        raise HTTPException(status_code=404, detail="Document not found.")
    return {"status": "deleted", "id": doc_id}


@app.get("/api/memory")
def memory_list() -> dict[str, Any]:
    return {"items": memory.items()}


@app.get("/api/memory/get")
def memory_get(query: str) -> dict[str, Any]:
    return {"query": query, "answer": memory.get(query)}


@app.post("/api/calculate")
def calculate(payload: CalculateRequest) -> dict[str, str]:
    return {"result": calc(payload.expression)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("mcp.server:app", host="127.0.0.1", port=8000, reload=True)
