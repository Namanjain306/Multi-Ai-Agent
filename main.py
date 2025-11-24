from graph.workflow import graph
from agents.memory import Memory

memory = Memory()

query = input("Ask anything: ")

result = graph.invoke({"user": query})

print("\n=== FINAL OUTPUT ===")
print("Plan:", result["plan"])
print("Research:", result["research"])
print("Answer:", result["answer"])
