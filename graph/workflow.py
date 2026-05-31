from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Optional

from agents.planner import plan
from agents.researcher import research
from agents.writer import write
from agents.memory import Memory


# --- Correct State Schema ---
class State(TypedDict):
    user: str
    plan: Optional[str]
    research: Optional[str]
    answer: Optional[str]


memory = Memory()


# --- Nodes ---
def planner_node(state: State):
    plan_text = plan(state["user"])
    state["plan"] = plan_text
    return state


def researcher_node(state: State):
    res = research(state["plan"])
    state["research"] = res
    return state


def writer_node(state: State):
    ans = write(state["research"])
    state["answer"] = ans
    memory.store(state["user"], ans)
    return state


# --- Workflow Graph ---
workflow = StateGraph(State)

workflow.add_node("PLAN", planner_node)
workflow.add_node("RESEARCH", researcher_node)
workflow.add_node("WRITE", writer_node)

workflow.add_edge(START, "PLAN")
workflow.add_edge("PLAN", "RESEARCH")
workflow.add_edge("RESEARCH", "WRITE")
workflow.add_edge("WRITE", END)

graph = workflow.compile()
