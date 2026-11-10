#Общий блокнот задачи. В него все агенты записывают свои результаты
from typing import TypedDict

#TypedDict это обычный словарь, у которого заранее описаны ключи и типы.
#total=False значит, что не все ключи обязаны быть заполнены с самого начала:
# в начале у нас есть только task, остальное агенты добавять по ходу

class State(TypedDict):
    task: str       #Исходная задача пользователя
    facts: str      #Результат Research Agent
    analysis: str   #Результат Analysis Agent
    report: str     #Резульат Writing Agent
    decision: str   #Результат Desicion Agent