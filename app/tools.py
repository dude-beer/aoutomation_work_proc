from pathlib import Path


# Рабочая папка агентов. Path(__file__) это путь к этому файлу, 
# .parent.parent поднимает нас на уровень выше app/, в корень проекта
WORKSPACE = (Path(__file__).resolve().parent.parent / "workspace").resolve()
WORKSPACE.mkdir(exist_ok=True) # создаём папку, если её нет

def list_files() -> str:
    """Возвращает список файлов в рабочей папке"""
    files = [p.name for p in WORKSPACE.iterdir() if p.is_file()]
    return "\n".join(files) if files else "Папка пуста."

def read_file(filename: str) -> str:
    """ Читает текстовый файл из рабочей папки.
    
    Args:
        filename: имя файла, например notes.txt
    """
    
    
    #resolve() превращает путь в абсолютный и раскрывает "..".
    # Так мы ловим попытку выйти из папки через "../../секрет.txt"
    path = (WORKSPACE / filename).resolve()
    if WORKSPACE not in path.parent:
        return "Ошибка: доступ разрешён только к рабочей папке"
    if not path.is_file():
        return "Ошибка, файл не найден"
    #Обрезаем текст: маленькая модель плохо переваривает очень длинный контекст
    return path.read_text(encoding="utf-8")[:6000]