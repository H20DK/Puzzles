"""
Модуль окна просмотра рекордов.
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Optional, Callable, Tuple

from constants import VARIANT_NAMES
from records import format_time


class RecordsWindow:
    """
    Класс окна просмотра рекордов.

    Отображает таблицу рекордов с возможностью выбора варианта.
    """

    def __init__(
        self,
        parent: tk.Toplevel,
        records: Dict[str, List[Dict[str, object]]],
        on_close: Callable[[], None],
    ) -> None:
        """
        Инициализация окна рекордов.

        Args:
            parent: Родительское окно Toplevel.
            records: Словарь рекордов.
            on_close: Callback при закрытии.
        """
        self._parent: tk.Toplevel = parent
        self._records: Dict[str, List[Dict[str, object]]] = records
        self._on_close: Callable[[], None] = on_close

        self._setup_ui()
        self._update_table(0)

    def _setup_ui(self) -> None:
        """Создаёт виджеты окна рекордов."""
        self._parent.title("🏆 Рекорды")
        self._parent.geometry("450x420")
        self._parent.resizable(False, False)
        self._parent.configure(bg="#2c3e50")

        title: tk.Label = tk.Label(
            self._parent,
            text="Таблица рекордов",
            font=("Arial", 18, "bold"),
            fg="#f1c40f",
            bg="#2c3e50",
        )
        title.pack(pady=(15, 10))

        select_frame: tk.Frame = tk.Frame(self._parent, bg="#2c3e50")
        select_frame.pack(pady=5)

        select_label: tk.Label = tk.Label(
            select_frame,
            text="Вариант:",
            font=("Arial", 12),
            fg="#ecf0f1",
            bg="#2c3e50",
        )
        select_label.pack(side="left", padx=(0, 10))

        self._variant_var: tk.StringVar = tk.StringVar(value=VARIANT_NAMES[0])
        self._variant_combo: ttk.Combobox = ttk.Combobox(
            select_frame,
            textvariable=self._variant_var,
            values=VARIANT_NAMES,
            state="readonly",
            width=20,
            font=("Arial", 11),
        )
        self._variant_combo.pack(side="left")
        self._variant_combo.bind("<<ComboboxSelected>>", self._on_variant_change)

        table_frame: tk.Frame = tk.Frame(self._parent, bg="#2c3e50")
        table_frame.pack(pady=10, padx=20, fill="both", expand=True)

        columns: Tuple[str, str, str] = ("place", "time", "date")
        self._tree: ttk.Treeview = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12,
        )

        self._tree.heading("place", text="#", anchor="center")
        self._tree.heading("time", text="Время", anchor="center")
        self._tree.heading("date", text="Дата", anchor="center")

        self._tree.column("place", width=50, anchor="center")
        self._tree.column("time", width=120, anchor="center")
        self._tree.column("date", width=200, anchor="center")

        style: ttk.Style = ttk.Style()
        style.configure("Treeview", font=("Arial", 11), rowheight=25)
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))

        scrollbar: ttk.Scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self._tree.yview
        )
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        btn_close: tk.Button = tk.Button(
            self._parent,
            text="Закрыть",
            command=self._close,
            font=("Arial", 12, "bold"),
            bg="#7f8c8d",
            fg="white",
            activebackground="#95a5a6",
            width=15,
            relief="flat",
            cursor="hand2",
        )
        btn_close.pack(pady=10)

    def _on_variant_change(self, event: Optional[tk.Event] = None) -> None:
        """
        Обработчик смены варианта в выпадающем списке.

        Args:
            event: Событие tkinter (не используется).
        """
        idx: int = self._variant_combo.current()
        if idx >= 0:
            self._update_table(idx)

    def _update_table(self, variant: int) -> None:
        """
        Обновляет таблицу рекордов для заданного варианта.

        Args:
            variant: Номер варианта (0–4).
        """
        for item in self._tree.get_children():
            self._tree.delete(item)

        key: str = str(variant)
        records_list: List[Dict[str, object]] = self._records.get(key, [])

        if not records_list:
            self._tree.insert(
                "", "end",
                values=("—", "Нет рекордов", "—"),
            )
            return

        for place, record in enumerate(records_list, start=1):
            try:
                time_val: float = float(record.get("time", 0))
                date_val: str = str(record.get("date", "—"))
                self._tree.insert(
                    "", "end",
                    values=(
                        place,
                        format_time(time_val),
                        date_val,
                    ),
                )
            except (ValueError, TypeError):
                continue

    def _close(self) -> None:
        """Закрывает окно рекордов."""
        self._parent.destroy()
        self._on_close()