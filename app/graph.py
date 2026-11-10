#Сборка графа

from langgraph.graph import StateGraph, START, END
from app.agents import researcher_agent, analysis_agent, writing_agent, decision_agent
from app.state import State

#Узел это функция: принимает состояние, возвращает ТОЛЬКО изменения.
#Langgraph сам вольёт их в общее состояние

def reaserch_node(state:State) -> str:
    facts = researcher_agent.run(
        f"Изучи документы в рабочей папке и собери факты, "
        f"относящиеся к задаче: {state['task']}"
    )
    return {"facts": facts}

def analysis_node(state:State) -> str:
    analysis = analysis_agent.run(
        f"Проанализируй факты применительно к задаче: {state['task']}",
        context=state['facts'],
    )
    return {"analysis": analysis}

def writing_node(state:State) -> str:
    report = writing_agent.run(
        f"Напиши отчёт по задаче: {state['task']}",
        context=f"ФАКТЫ: \n{state['facts']}\n\nАНАЛИЗ\n{state['analysis']}",
    )
    return {"report": report}

def decision_node(state:State) -> str:
    decision = decision_agent.run("Оцени отчёт.", context=state['report'])
    
    return {"decision": decision}

def build_graph():
    
    #Говорим графу, какой формат состояния у нас используется
    graf = StateGraph(State)
    
    #Реализуем узлы. ВАЖНО: имя узла не должно совпадать с ключом состояния
    # (поэтому analyst а не analysis), иначе Langgraph выдаст ошибку
    
    graf.add_node("researcher", reaserch_node)
    graf.add_node("analyst", analysis_node)
    graf.add_node("writer", writing_node)
    graf.add_node("decider", decision_node)
    
    #Рёбра: порядок выполнения. START и END это специальные точки входа и выхода
    graf.add_edge(START, "researcher")
    graf.add_edge("researcher","analyst")
    graf.add_edge("analyst","writer")
    graf.add_edge("writer", "decider")
    graf.add_edge("decider", END)
    
    #compile() проверяет граф (нет ли обрывов) и делает его запускаемым
    return graf.compile()