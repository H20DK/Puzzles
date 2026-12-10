"""
Модуль главного меню приложения.
"""

import tkinter as tk
from typing import Dict, List, Optional

from constants import NUM_VARIANTS
from records import load_records
from ui.variant_selector import VariantSelector
from ui.game_window import GameWindow
from ui.records_window import RecordsWindow


class MainMenu:
    """
    Класс главного меню приложения.

    Отображает кнопки «Новая игра», «Рекорды» и «Выход».
    """

    def __init__(self, root: tk.Tk) -> None:
        """
        Инициализация главного меню.

        Args:
            root: Корневое окно tkinter.
        """
        self._root: tk.Tk = root
        self._records: Dict[str, List[Dict[str, object]]] = load_records()
        self._current_window: Optional[tk.Toplevel] = None

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт виджеты главного меню."""
        for widget in self._root.winfo_children():
            widget.destroy()

        self._root.title("Игра «Паззлы»")
        self._root.geometry("420x350")
        self._root.resizable(False, False)
        self._root.configure(bg="#2c3e50")

        title_frame: tk.Frame = tk.Frame(self._root, bg="#2c3e50")
        title_frame.pack(pady=(40, 10))

        title_label: tk.Label = tk.Label(
            title_frame,
            text="🧩 ПАЗЗЛЫ 🧩",
            font=("Arial", 28, "bold"),
            fg="#ecf0f1",
            bg="#2c3e50",
        )
        title_label.pack()

        subtitle_label: tk.Label = tk.Label(
            title_frame,
            text="Собери картинку в правильном порядке!",
            font=("Arial", 12),
            fg="#bdc3c7",
            bg="#2c3e50",
        )
        subtitle_label.pack(pady=(5, 0))

        btn_frame: tk.Frame = tk.Frame(self._root, bg="#2c3e50")
        btn_frame.pack(pady=30)

        btn_style: dict = {
            "font": ("Arial", 14, "bold"),
            "width": 20,
            "height": 2,
            "relief": "flat",
            "cursor": "hand2",
            "bd": 0,
        }

        btn_new: tk.Button = tk.Button(
            btn_frame,
            text="🎮  Новая игра",
            command=self._open_variant_selector,  # ИЗМЕНЕНО
            bg="#27ae60",
            fg="white",
            activebackground="#2ecc71",
            activeforeground="white",
            **btn_style,
        )
        btn_new.pack(pady=8)

        btn_records: tk.Button = tk.Button(
            btn_frame,
            text="🏆  Рекорды",
            command=self._show_records,
            bg="#2980b9",
            fg="white",
            activebackground="#3498db",
            activeforeground="white",
            **btn_style,
        )
        btn_records.pack(pady=8)

        btn_exit: tk.Button = tk.Button(
            btn_frame,
            text="🚪  Выход",
            command=self._root.quit,
            bg="#c0392b",
            fg="white",
            activebackground="#e74c3c",
            activeforeground="white",
            **btn_style,
        )
        btn_exit.pack(pady=8)

    # === НОВЫЕ МЕТОДЫ ===

    def _open_variant_selector(self) -> None:
        """Открывает окно выбора варианта пазла."""
        self._close_current_window()
        self._current_window = tk.Toplevel(self._root)
        self._current_window.protocol(
            "WM_DELETE_WINDOW", self._on_selector_cancel
        )
        VariantSelector(
            parent=self._current_window,
            on_select=self._on_variant_selected,
            on_cancel=self._on_selector_cancel,
        )

    def _on_variant_selected(self, variant: int) -> None:
        """
        Вызывается при выборе варианта в окне выбора.

        Args:
            variant: Номер выбранного варианта.
        """
        self._close_current_window()
        self._current_window = tk.Toplevel(self._root)
        self._current_window.protocol(
            "WM_DELETE_WINDOW", self._on_game_window_close
        )
        GameWindow(
            parent=self._current_window,
            variant=variant,
            records=self._records,
            on_close=self._on_game_window_close,
        )

    def _on_selector_cancel(self) -> None:
        """Обработчик отмены выбора варианта."""
        self._close_current_window()

    # === СУЩЕСТВУЮЩИЕ МЕТОДЫ (без изменений) ===

    def _show_records(self) -> None:
        """Открывает окно просмотра рекордов."""
        self._close_current_window()
        self._current_window = tk.Toplevel(self._root)
        self._current_window.protocol(
            "WM_DELETE_WINDOW", self._on_records_window_close
        )
        RecordsWindow(
            parent=self._current_window,
            records=self._records,
            on_close=self._on_records_window_close,
        )

    def _on_game_window_close(self) -> None:
        """Обработчик закрытия окна игры."""
        self._close_current_window()

    def _on_records_window_close(self) -> None:
        """Обработчик закрытия окна рекордов."""
        self._records = load_records()
        self._close_current_window()

    def _close_current_window(self) -> None:
        """Закрывает текущее дочернее окно, если оно открыто."""
        if self._current_window is not None:
            try:
                self._current_window.destroy()
            except tk.TclError:
                pass
            self._current_window = None