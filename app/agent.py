from dataclasses import dataclass, field
from app.llm import chat

MAX_STEPS = 6 #Защита от бесконечного цикла


@dataclass
class Agent:
    name: str #Имя агента, нужно для логов
    role: str # системный промт: кто он и как должен отвечать 
    
    #Список функций, доступный агенту. field(default_factory=list)
    # нужен, чтобы у каждого агента был свой отдельный список
    tools: list = field(default_factory=list)
    
    def run(self, task: str, context: str = "") -> str:
        """Выполняет задачу. context это результат работы предыдущих агентов"""
        promt = task
        if context:
            #Если контекст, то добавляем его к задаче отдельным блоком,
            # чтобы модель видела, где данные, а где задание
            promt = (
                f"Результат предыдущих агентов: \n {context} \n\n"
                f"Твоя задача: \n {task}"
            )
            
        print(f"[{self.name}] работает...")
        messages = [
            {"role": "system", "content": self.role},
            {"role": "user", "content": promt},
        ]
        
        #Словарь "имя функции -> сама функция", чтобы найти её по имени от модели
        tool_map = {f.__name__: f for f in self.tools}
        
        for _ in range(MAX_STEPS):
            msg = chat(messages, tools=self.tools or None)
            messages.append(msg) #Сохраняем ответ модели в историю
            
            #Нет прось вызвать функцию - значит это финальный ответ
            if not msg.tool_calls:
                return msg.content
            
            for call in msg.tool_calls:
                name = call.function.name
                args = call.function.arguments # словарь аргументов
                print(f"[{self.name}] инструмент: {name}({args})")
                
            func = tool_map.get(name)    
            try:
                result = func(**args) if func else f"Нет инструмента {name}"
            except Exception as e:
                #Ошбику для модели отдаём как текст. она может исправиться сама
                result = f"Ошибка: {e}"
                
            messages.append(
                {"role": "tool", "tool_name": name, "content": str(result)}
            )
            
        return "Ошибка: агент превысил лимит шагов"