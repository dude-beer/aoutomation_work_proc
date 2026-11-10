from app.graph import build_graph

graph = build_graph()

# Печатаем схему графа в формате Mermaid (можно вставить на mermaid.live
# и увидеть картинку со стрелками)
print(graph.get_graph().draw_mermaid())

# invoke запускает граф. Передаём начальное состояние: пока только task.
result = graph.invoke(
    {
        "task": "Стоит ли компании перейти с облачных LLM на локальные? "
        "Учти данные из документов."
    }
)

# На выходе то же состояние, но уже заполненное всеми агентами
print("\n===== ФАКТЫ =====\n", result["facts"])
print("\n===== АНАЛИЗ =====\n", result["analysis"])
print("\n===== ОТЧЁТ =====\n", result["report"])
print("\n===== РЕШЕНИЕ =====\n", result["decision"])