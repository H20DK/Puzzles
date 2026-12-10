"""
Модуль окна игры.
"""

import tkinter as tk
from tkinter import messagebox
import random
import time
from typing import Dict, List, Optional, Callable

try:
    from PIL import Image, ImageTk
except ImportError:
    raise SystemExit(
        "Ошибка: библиотека Pillow не установлена.\n"
        "Выполните: pip install Pillow"
    )

from constants import (
    PIECE_SIZE,
    GRID_SIZE,
    NUM_PIECES,
    NUM_VARIANTS,
    TIMER_INTERVAL_MS,
    VARIANT_NAMES,
)
from generators import get_puzzle_pieces, create_empty_image
from records import add_record, save_records, format_time
from ui.records_window import RecordsWindow


class GameWindow:
    """
    Класс окна игры.

    Отображает два поля 3×3: поле фрагментов (справа)
    и поле сборки (слева). Ведёт таймер, обрабатывает
    щелчки мыши и определяет победу/поражение.
    """

    def __init__(
        self,
        parent: tk.Toplevel,
        variant: int,
        records: Dict[str, List[Dict[str, object]]],
        on_close: Callable[[], None],
    ) -> None:
        """
        Инициализация окна игры.

        Args:
            parent: Родительское окно Toplevel.
            variant: Номер варианта пазла (0–4).
            records: Словарь рекордов.
            on_close: Callback при закрытии окна.
        """
        self._parent: tk.Toplevel = parent
        self._variant: int = variant  # ИЗМЕНЕНО: теперь вариант фиксирован
        self._records: Dict[str, List[Dict[str, object]]] = records
        self._on_close: Callable[[], None] = on_close

        self._game_active: bool = True
        self._expected_piece: int = 0
        self._placed_pieces: set = set()
        self._start_time: float = 0.0
        self._timer_id: Optional[str] = None

        # ИЗМЕНЕНО: сохраняем ссылки на ячейки правого поля по индексу фрагмента
        self._right_cells_by_piece: Dict[int, tk.Label] = {}

        self._init_game_state()
        self._setup_ui()
        self._start_timer()

    def _init_game_state(self) -> None:
        """Инициализирует состояние игры: перемешивает фрагменты."""
        all_pieces: List[Image.Image] = get_puzzle_pieces(self._variant)
        self._shuffled_order: List[int] = list(range(NUM_PIECES))
        random.shuffle(self._shuffled_order)

        self._piece_photos: List[ImageTk.PhotoImage] = []
        self._empty_photo: ImageTk.PhotoImage = ImageTk.PhotoImage(
            create_empty_image()
        )

        for piece_img in all_pieces:
            self._piece_photos.append(ImageTk.PhotoImage(piece_img))

    def _setup_ui(self) -> None:
        """Создаёт виджеты окна игры."""
        self._parent.title(
            f"Паззлы — {VARIANT_NAMES[self._variant]} (вариант "
            f"{self._variant + 1})"
        )
        self._parent.geometry("700x580")  # ИЗМЕНЕНО: чуть выше (для кнопки)
        self._parent.resizable(False, False)
        self._parent.configure(bg="#34495e")

        top_frame: tk.Frame = tk.Frame(self._parent, bg="#34495e")
        top_frame.pack(fill="x", padx=20, pady=(15, 5))

        variant_label: tk.Label = tk.Label(
            top_frame,
            text=f"Вариант: {VARIANT_NAMES[self._variant]}",
            font=("Arial", 14, "bold"),
            fg="#ecf0f1",
            bg="#34495e",
        )
        variant_label.pack(side="left")

        self._timer_label: tk.Label = tk.Label(
            top_frame,
            text="Время: 00:00.0",
            font=("Arial", 14, "bold"),
            fg="#f1c40f",
            bg="#34495e",
        )
        self._timer_label.pack(side="right")

        instr_label: tk.Label = tk.Label(
            self._parent,
            text="Щёлкайте по фрагментам СПРАВА в порядке слева-направо, "
                 "сверху-вниз (1→9). Одна ошибка — проигрыш!",
            font=("Arial", 10),
            fg="#bdc3c7",
            bg="#34495e",
            wraplength=650,
        )
        instr_label.pack(pady=(0, 10))

        fields_frame: tk.Frame = tk.Frame(self._parent, bg="#34495e")
        fields_frame.pack(pady=5)

        # === Левое поле: сборка ===
        left_frame: tk.Frame = tk.Frame(fields_frame, bg="#34495e")
        left_frame.pack(side="left", padx=20)

        left_title: tk.Label = tk.Label(
            left_frame,
            text="Сборка",
            font=("Arial", 12, "bold"),
            fg="#2ecc71",
            bg="#34495e",
        )
        left_title.pack(pady=(0, 5))

        self._left_grid: tk.Frame = tk.Frame(
            left_frame,
            bg="#2c3e50",
            highlightbackground="#2ecc71",
            highlightthickness=2,
        )
        self._left_grid.pack()

        self._left_cells: List[tk.Label] = []
        for row in range(GRID_SIZE):
            for col in range(GRID_SIZE):
                cell: tk.Label = tk.Label(
                    self._left_grid,
                    image=self._empty_photo,
                    width=PIECE_SIZE,
                    height=PIECE_SIZE,
                    borderwidth=1,
                    relief="solid",
                    bg="#2c3e50",
                )
                cell.grid(row=row, column=col, padx=1, pady=1)
                self._left_cells.append(cell)

        # === Правое поле: фрагменты ===
        right_frame: tk.Frame = tk.Frame(fields_frame, bg="#34495e")
        right_frame.pack(side="left", padx=20)

        right_title: tk.Label = tk.Label(
            right_frame,
            text="Фрагменты",
            font=("Arial", 12, "bold"),
            fg="#3498db",
            bg="#34495e",
        )
        right_title.pack(pady=(0, 5))

        self._right_grid: tk.Frame = tk.Frame(
            right_frame,
            bg="#2c3e50",
            highlightbackground="#3498db",
            highlightthickness=2,
        )
        self._right_grid.pack()

        self._right_cells: List[tk.Label] = []
        self._right_cells_by_piece = {}  # ИЗМЕНЕНО: сбрасываем словарь

        for idx in range(NUM_PIECES):
            row: int = idx // GRID_SIZE
            col: int = idx % GRID_SIZE
            piece_idx: int = self._shuffled_order[idx]

            cell: tk.Label = tk.Label(
                self._right_grid,
                image=self._piece_photos[piece_idx],
                width=PIECE_SIZE,
                height=PIECE_SIZE,
                borderwidth=1,
                relief="raised",
                bg="#2c3e50",
                cursor="hand2",
            )
            cell.bind(
                "<Button-1>",
                lambda event, p_idx=piece_idx, c=cell:
                    self._on_piece_clicked(p_idx, c),
            )
            cell.bind(
                "<Enter>",
                lambda e, c=cell: c.config(relief="ridge")
                if self._game_active else None,
            )
            cell.bind(
                "<Leave>",
                lambda e, c=cell: c.config(relief="raised")
                if self._game_active else None,
            )
            cell.grid(row=row, column=col, padx=1, pady=1)
            self._right_cells.append(cell)
            # ИЗМЕНЕНО: сохраняем соответствие piece_idx -> cell
            self._right_cells_by_piece[piece_idx] = cell

        # === Нижние кнопки ===
        btn_frame: tk.Frame = tk.Frame(self._parent, bg="#34495e")
        btn_frame.pack(pady=15)

        btn_config: dict = {
            "font": ("Arial", 11, "bold"),
            "width": 13,  # ИЗМЕНЕНО: чуть уже, чтобы поместились 4 кнопки
            "height": 1,
            "relief": "flat",
            "cursor": "hand2",
            "bd": 0,
        }

        btn_restart: tk.Button = tk.Button(
            btn_frame,
            text="🔄 Заново",
            command=self._restart_game,
            bg="#e67e22",
            fg="white",
            activebackground="#f39c12",
            **btn_config,
        )
        btn_restart.pack(side="left", padx=5)

        # === НОВАЯ КНОПКА: Подсказка ===
        self._btn_hint: tk.Button = tk.Button(
            btn_frame,
            text="💡 Подсказка",
            command=self._show_hint,
            bg="#9b59b6",
            fg="white",
            activebackground="#8e44ad",
            **btn_config,
        )
        self._btn_hint.pack(side="left", padx=5)

        btn_records: tk.Button = tk.Button(
            btn_frame,
            text="🏆 Рекорды",
            command=self._open_records,
            bg="#2980b9",
            fg="white",
            activebackground="#3498db",
            **btn_config,
        )
        btn_records.pack(side="left", padx=5)

        btn_menu: tk.Button = tk.Button(
            btn_frame,
            text="🏠 Меню",
            command=self._go_to_menu,
            bg="#7f8c8d",
            fg="white",
            activebackground="#95a5a6",
            **btn_config,
        )
        btn_menu.pack(side="left", padx=5)

        self._hint_label: tk.Label = tk.Label(
            self._parent,
            text=f"Следующий: фрагмент №1",
            font=("Arial", 11),
            fg="#95a5a6",
            bg="#34495e",
        )
        self._hint_label.pack(pady=(0, 5))

    def _on_piece_clicked(self, piece_idx: int, cell: tk.Label) -> None:
        """
        Обработчик щелчка по фрагменту в правом поле.

        Args:
            piece_idx: Индекс фрагмента (0–8) в исходной картинке.
            cell: Виджет Label, по которому щёлкнули.
        """
        if not self._game_active:
            return

        if piece_idx in self._placed_pieces:
            return

        if piece_idx == self._expected_piece:
            self._placed_pieces.add(piece_idx)

            self._left_cells[piece_idx].config(
                image=self._piece_photos[piece_idx]
            )

            cell.config(image=self._empty_photo, relief="solid",
                        cursor="arrow")
            cell.unbind("<Button-1>")
            cell.unbind("<Enter>")
            cell.unbind("<Leave>")

            self._expected_piece += 1

            if self._expected_piece < NUM_PIECES:
                self._hint_label.config(
                    text=f"Следующий: фрагмент "
                         f"№{self._expected_piece + 1}"
                )
            else:
                self._hint_label.config(text="Все фрагменты размещены!")

            if self._expected_piece == NUM_PIECES:
                self._game_won()
        else:
            self._game_lost(piece_idx)

    def _game_won(self) -> None:
        """Обрабатывает победу: останавливает таймер, сохраняет рекорд."""
        self._game_active = False
        self._stop_timer()
        self._btn_hint.config(state="disabled")  # ИЗМЕНЕНО

        elapsed: float = time.time() - self._start_time
        time_str: str = format_time(elapsed)

        try:
            add_record(self._records, self._variant, elapsed)
            save_records(self._records)
        except (IOError, ValueError) as e:
            print(f"Ошибка сохранения рекорда: {e}")

        self._hint_label.config(text="🎉 ПОБЕДА!", fg="#2ecc71",
                                font=("Arial", 14, "bold"))

        messagebox.showinfo(
            "Победа!",
            f"Поздравляем! Вы собрали пазл «{VARIANT_NAMES[self._variant]}»\n"
            f"за {time_str}!",
        )

    def _game_lost(self, wrong_piece: int) -> None:
        """
        Обрабатывает проигрыш.

        Args:
            wrong_piece: Индекс фрагмента, по которому щёлкнули ошибочно.
        """
        self._game_active = False
        self._stop_timer()
        self._btn_hint.config(state="disabled")  # ИЗМЕНЕНО

        expected: int = self._expected_piece + 1
        clicked: int = wrong_piece + 1

        for cell in self._right_cells:
            cell.config(cursor="arrow")

        self._hint_label.config(text="❌ ОШИБКА!", fg="#e74c3c",
                                font=("Arial", 14, "bold"))

        messagebox.showerror(
            "Проигрыш!",
            f"Вы ошиблись!\n"
            f"Ожидался фрагмент №{expected}, "
            f"но вы выбрали фрагмент №{clicked}.\n\n"
            f"Попробуйте ещё раз!",
        )

    # === НОВЫЙ МЕТОД: Подсказка ===

    def _show_hint(self) -> None:
        """
        Подсвечивает нужный фрагмент в правом поле.

        Находит ячейку, содержащую ожидаемый фрагмент,
        и временно меняет её рамку на жёлтую толстую.
        """
        if not self._game_active:
            return
        if self._expected_piece >= NUM_PIECES:
            return

        target_piece: int = self._expected_piece
        cell: Optional[tk.Label] = self._right_cells_by_piece.get(target_piece)
        if cell is None:
            return

        # Подсветка: толстая жёлтая рамка
        cell.config(
            highlightbackground="#f1c40f",
            highlightthickness=4,
            relief="ridge",
        )

        # Убираем подсветку через 1.5 секунды
        self._parent.after(1500, lambda: self._remove_hint(cell))

    def _remove_hint(self, cell: tk.Label) -> None:
        """
        Убирает подсветку с ячейки.

        Args:
            cell: Виджет Label, с которого нужно убрать подсветку.
        """
        try:
            cell.config(
                highlightbackground="#2c3e50",
                highlightthickness=0,
                relief="raised",
            )
        except tk.TclError:
            pass  # Ячейка уже удалена

    # === МЕТОДЫ ТАЙМЕРА (без изменений) ===

    def _start_timer(self) -> None:
        """Запускает таймер игры."""
        self._start_time = time.time()
        self._update_timer()

    def _stop_timer(self) -> None:
        """Останавливает таймер."""
        if self._timer_id is not None:
            try:
                self._parent.after_cancel(self._timer_id)
            except (tk.TclError, ValueError):
                pass
            self._timer_id = None

    def _update_timer(self) -> None:
        """Обновляет отображение таймера (рекурсивно через after)."""
        if not self._game_active:
            return
        try:
            elapsed: float = time.time() - self._start_time
            self._timer_label.config(text=f"Время: {format_time(elapsed)}")
            self._timer_id = self._parent.after(
                TIMER_INTERVAL_MS, self._update_timer
            )
        except tk.TclError:
            pass

    # === ИЗМЕНЁННЫЙ МЕТОД: Заново (тот же вариант) ===

    def _restart_game(self) -> None:
        """
        Перезапускает игру с ТЕМ ЖЕ вариантом,
        но с новым перемешиванием фрагментов.
        """
        self._stop_timer()
        # Сохраняем текущий вариант
        current_variant: int = self._variant
        # Закрываем текущее окно
        self._parent.destroy()
        # Создаём новое окно с тем же вариантом
        new_window: tk.Toplevel = tk.Toplevel(self._parent.master)
        new_window.protocol("WM_DELETE_WINDOW", self._on_close)
        GameWindow(
            parent=new_window,
            variant=current_variant,  # ИЗМЕНЕНО: тот же вариант
            records=self._records,
            on_close=self._on_close,
        )

    def _open_records(self) -> None:
        """Открывает окно рекордов."""
        records_win: tk.Toplevel = tk.Toplevel(self._parent)
        records_win.title("Рекорды")
        RecordsWindow(
            parent=records_win,
            records=self._records,
            on_close=lambda: None,
        )

    def _go_to_menu(self) -> None:
        """Возвращается в главное меню."""
        self._stop_timer()
        self._parent.destroy()
        self._on_close()