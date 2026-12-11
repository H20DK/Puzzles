"""
Используемые библиотеки:
- tkinter: Создание графического интерфейса (окна, кнопки, виджеты).
- Pillow (PIL): Генерация изображений, обработка и нарезка пользовательских фото.
- json: Сохранение и загрузка таблицы рекордов в файл.
- random: Случайное перемешивание фрагментов пазла.
- time: Отслеживание времени прохождения игры.
- datetime: Фиксация даты и времени установки рекорда.
- os: Проверка наличия файлов на диске.
- colorsys: Преобразование цветов для генерации градиентов.
- typing: Аннотация типов данных для читаемости кода.
"""

"""
Главный модуль приложения.
"""

import tkinter as tk

from ui.main_menu import MainMenu


def main() -> None:
    """
    Главная функция приложения.

    Создаёт корневое окно tkinter и запускает главное меню.
    """
    try:
        root: tk.Tk = tk.Tk()
        root.title("Игра «Паззлы»")

        root.update_idletasks()
        screen_w: int = root.winfo_screenwidth()
        screen_h: int = root.winfo_screenheight()
        x: int = (screen_w - 420) // 2
        y: int = (screen_h - 350) // 2
        root.geometry(f"420x350+{x}+{y}")

        menu: MainMenu = MainMenu(root)

        root.protocol("WM_DELETE_WINDOW", root.quit)
        root.mainloop()

    except tk.TclError as e:
        print(f"Ошибка инициализации графического интерфейса: {e}")
        print("Убедитесь, что система поддерживает графический режим.")
    except Exception as e:
        print(f"Непредвиденная ошибка: {e}")
        raise


if __name__ == "__main__":
    main()