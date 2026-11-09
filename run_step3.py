from app.agents import researcher_agent

result = researcher_agent.run(
    "Изучи документы в рабочей папке и собер факты о компании."
)

print("\n =======РЕЗУЛЬТАТ=========")
print(result)