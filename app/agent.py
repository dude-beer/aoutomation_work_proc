from dataclasses import dataclass, field

from app.llm import chat

MAX_STEPS = 6  # защита от бесконечного цикла


@dataclass
class Agent:
    name: str
    role: str
    tools: list = field(default_factory=list)
    # Если True, агент не имеет права отвечать, пока не вызвал хотя бы
    # один инструмент (защита от выдуманных ответов).
    must_use_tools: bool = False

    def run(self, task: str, context: str = "") -> str:
        prompt = task
        if context:
            prompt = (
                f"Результат работы предыдущих агентов:\n{context}\n\n"
                f"Твоя задача:\n{task}"
            )

        print(f"[{self.name}] работает...")
        messages = [
            {"role": "system", "content": self.role},
            {"role": "user", "content": prompt},
        ]
        tool_map = {f.__name__: f for f in self.tools}

        seen_calls = set()   # уже выполненные вызовы, ловим повторы
        used_tools = False   # вызывал ли агент хоть один инструмент

        for _ in range(MAX_STEPS):
            msg = chat(messages, tools=self.tools or None)
            messages.append(msg)

            if not msg.tool_calls:
                # Модель хочет ответить. Но если она обязана работать с
                # инструментами и не сделала этого, возвращаем её обратно.
                if self.must_use_tools and not used_tools:
                    print(f"[{self.name}] ответ без инструментов, возвращаю")
                    messages.append(
                        {
                            "role": "user",
                            "content": "Ты не использовал инструменты, поэтому "
                            "твой ответ выдуман. Сначала вызови нужные "
                            "инструменты, получи данные и только потом отвечай.",
                        }
                    )
                    continue
                return msg.content

            for call in msg.tool_calls:
                name = call.function.name
                args = call.function.arguments
                print(f"[{self.name}] инструмент: {name}({args})")
                used_tools = True

                key = (name, str(sorted(args.items())))
                if key in seen_calls:
                    result = (
                        "Этот вызов уже выполнялся, его результат есть выше в "
                        "истории. Не вызывай инструменты повторно, напиши "
                        "итоговый ответ."
                    )
                else:
                    seen_calls.add(key)
                    func = tool_map.get(name)
                    try:
                        result = func(**args) if func else f"Нет инструмента {name}"
                    except Exception as e:
                        result = f"Ошибка: {e}"
                    print(f"[{self.name}]   -> получено {len(str(result))} символов")

                messages.append(
                    {"role": "tool", "tool_name": name, "content": str(result)}
                )

        # Лимит шагов исчерпан: просим финальный ответ без инструментов
        messages.append(
            {
                "role": "user",
                "content": "Хватит вызывать инструменты. Дай итоговый ответ "
                "по уже полученным данным.",
            }
        )
        return chat(messages).content