from graph.workflow import graph

user_input = input("Ask anything: ")

result = graph.invoke({"user": user_input})

print("\n=== FINAL OUTPUT ===")
print("Plan:", result.get("plan"))
print("Research:", result.get("research"))
print("Answer:", result.get("answer"))
