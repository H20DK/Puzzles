"""
Модуль окна выбора варианта пазла.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Optional, Callable

from constants import (
    NUM_VARIANTS,
    VARIANT_NAMES,
    CUSTOM_VARIANT_INDEX,
    SUPPORTED_IMAGE_FORMATS,
)
from generators import load_custom_image


class VariantSelector:
    """
    Окно выбора варианта пазла.

    Отображает кнопки для каждого из NUM_VARIANTS вариантов,
    включая возможность загрузить свою картинку.
    """

    def __init__(
        self,
        parent: tk.Toplevel,
        on_select: Callable[[int], None],
        on_cancel: Callable[[], None],
    ) -> None:
        """
        Инициализация окна выбора варианта.

        Args:
            parent: Родительское окно.
            on_select: Callback при выборе варианта (принимает номер варианта).
            on_cancel: Callback при отмене (закрытие окна).
        """
        self._parent: tk.Toplevel = parent
        self._on_select: Callable[[int], None] = on_select
        self._on_cancel: Callable[[], None] = on_cancel

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт виджеты окна выбора."""
        self._parent.title("Выбор варианта")
        self._parent.geometry("400x480")  # ИЗМЕНЕНО: чуть выше
        self._parent.resizable(False, False)
        self._parent.configure(bg="#2c3e50")
        self._parent.protocol("WM_DELETE_WINDOW", self._on_cancel)

        title: tk.Label = tk.Label(
            self._parent,
            text="Выберите вариант пазла:",
            font=("Arial", 16, "bold"),
            fg="#ecf0f1",
            bg="#2c3e50",
        )
        title.pack(pady=(20, 15))

        # Кнопки вариантов
        btn_frame: tk.Frame = tk.Frame(self._parent, bg="#2c3e50")
        btn_frame.pack(pady=10)

        colors: list = [
            "#e74c3c", "#27ae60", "#2980b9", "#f39c12", "#8e44ad",
            "#16a085",  # ИЗМЕНЕНО: цвет для "Моя картинка"
        ]

        # Встроенные варианты (0..4)
        for idx in range(NUM_VARIANTS - 1):
            btn: tk.Button = tk.Button(
                btn_frame,
                text=f"{idx + 1}. {VARIANT_NAMES[idx]}",
                font=("Arial", 12, "bold"),
                width=22,
                height=1,
                bg=colors[idx],
                fg="white",
                activebackground=colors[idx],
                activeforeground="white",
                relief="flat",
                cursor="hand2",
                command=lambda v=idx: self._select(v),
            )
            btn.pack(pady=5)

        # === НОВАЯ КНОПКА: Своя картинка ===
        btn_custom: tk.Button = tk.Button(
            btn_frame,
            text=f"📁 {VARIANT_NAMES[CUSTOM_VARIANT_INDEX]}",
            font=("Arial", 12, "bold"),
            width=22,
            height=1,
            bg=colors[CUSTOM_VARIANT_INDEX],
            fg="white",
            activebackground=colors[CUSTOM_VARIANT_INDEX],
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self._load_custom_image,  # НОВЫЙ ОБРАБОТЧИК
        )
        btn_custom.pack(pady=5)

        # Кнопка отмены
        btn_cancel: tk.Button = tk.Button(
            self._parent,
            text="Отмена",
            font=("Arial", 11),
            width=15,
            bg="#7f8c8d",
            fg="white",
            activebackground="#95a5a6",
            relief="flat",
            cursor="hand2",
            command=self._on_cancel,
        )
        btn_cancel.pack(pady=15)

    def _select(self, variant: int) -> None:
        """
        Обрабатывает выбор встроенного варианта.

        Args:
            variant: Номер выбранного варианта.
        """
        self._on_select(variant)

    # === НОВЫЙ МЕТОД ===

    def _load_custom_image(self) -> None:
        """
        Открывает диалог выбора файла, загружает изображение
        и запускает игру с пользовательской картинкой.
        """
        # Открываем диалог выбора файла
        file_path: str = filedialog.askopenfilename(
            parent=self._parent,
            title="Выберите изображение",
            filetypes=SUPPORTED_IMAGE_FORMATS,
        )

        # Пользователь нажал "Отмена"
        if not file_path:
            return

        # Пытаемся загрузить и обработать изображение
        try:
            load_custom_image(file_path)
        except FileNotFoundError as e:
            messagebox.showerror(
                "Ошибка",
                f"Файл не найден:\n{e}",
            )
            return
        except ValueError as e:
            messagebox.showerror(
                "Ошибка",
                f"Не удалось загрузить изображение:\n{e}",
            )
            return
        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Непредвиденная ошибка:\n{e}",
            )
            return

        # Успех — запускаем игру с пользовательским вариантом
        self._on_select(CUSTOM_VARIANT_INDEX)