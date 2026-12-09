#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Модуль реализует игру «Паззлы» с графическим интерфейсом.

Игрок должен собрать картинку из 9 фрагментов (3×3), щелкая
по ним в правильном порядке (слева направо, сверху вниз).
При одной ошибке — проигрыш. Ведётся учёт времени и рекорды.

Требования: Python 3.8+, tkinter, Pillow.
"""

import tkinter as tk
from tkinter import messagebox, ttk
import random
import time
import json
import os
import colorsys
from typing import List, Dict, Tuple, Optional, Callable
from datetime import datetimeд

try:
    from PIL import Image, ImageDraw, ImageTk, ImageFont
except ImportError:
    raise SystemExit(
        "Ошибка: библиотека Pillow не установлена.\n"
        "Выполните: pip install Pillow"
    )

# ========================== КОНСТАНТЫ ==========================

PIECE_SIZE: int = 100          # Размер одного фрагмента (px)
GRID_SIZE: int = 3             # Сетка 3×3
NUM_PIECES: int = GRID_SIZE * GRID_SIZE  # 9 фрагментов
IMAGE_SIZE: int = PIECE_SIZE * GRID_SIZE  # 300×300
NUM_VARIANTS: int = 5          # Количество вариантов пазлов
RECORDS_FILE: str = "records.json"
TIMER_INTERVAL_MS: int = 100   # Интервал обновления таймера (мс)

# Имена вариантов пазлов
VARIANT_NAMES: List[str] = [
    "Радуга",
    "Цветная сетка",
    "Мишень",
    "Числа",
    "Закат",
]

# ====================== ГЕНЕРАЦИЯ ИЗОБРАЖЕНИЙ ======================


def _hsv_to_rgb(h: float, s: float, v: float) -> Tuple[int, int, int]:
    """
    Преобразует цвет из HSV в RGB.

    Args:
        h: Тон (0.0–1.0).
        s: Насыщенность (0.0–1.0).
        v: Яркость (0.0–1.0).

    Returns:
        Кортеж (R, G, B) со значениями 0–255.
    """
    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def _try_load_font(size: int) -> ImageFont.FreeTypeFont:
    """
    Пытается загрузить TrueType-шрифт заданного размера.

    Перебирает стандартные пути шрифтов в ОС.
    При неудаче возвращает шрифт по умолчанию.

    Args:
        size: Размер шрифта в пунктах.

    Returns:
        Объект шрифта PIL.
    """
    font_paths: List[str] = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
    ]
    for path in font_paths:
        try:
            return ImageFont.truetype(path, size)
        except (IOError, OSError):
            continue
    return ImageFont.load_default()


def generate_rainbow() -> Image.Image:
    """
    Генерирует изображение «Радуга» — диагональный градиент.

    Returns:
        PIL.Image размером IMAGE_SIZE × IMAGE_SIZE.
    """
    img: Image.Image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)
    for x in range(IMAGE_SIZE):
        hue: float = x / IMAGE_SIZE
        r, g, b = _hsv_to_rgb(hue, 1.0, 1.0)
        draw.line([(x, 0), (x, IMAGE_SIZE - 1)], fill=(r, g, b))
    # Добавим горизонтальные линии для контраста
    for y in range(0, IMAGE_SIZE, 30):
        alpha: int = 40 + int(30 * (y / IMAGE_SIZE))
        draw.line(
            [(0, y), (IMAGE_SIZE - 1, y)],
            fill=(alpha, alpha, alpha),
            width=1,
        )
    return img


def generate_color_grid() -> Image.Image:
    """
    Генерирует изображение «Цветная сетка» — 9 разноцветных квадратов.

    Returns:
        PIL.Image размером IMAGE_SIZE × IMAGE_SIZE.
    """
    colors: List[Tuple[int, int, int]] = [
        (220, 50, 50),   # красный
        (50, 180, 50),   # зелёный
        (50, 80, 220),   # синий
        (240, 200, 40),  # жёлтый
        (200, 50, 200),  # фиолетовый
        (40, 200, 200),  # циан
        (240, 140, 40),  # оранжевый
        (140, 60, 200),  # пурпурный
        (60, 160, 100),  # бирюзовый
    ]
    img: Image.Image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), (40, 40, 40))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)
    for i, color in enumerate(colors):
        row: int = i // GRID_SIZE
        col: int = i % GRID_SIZE
        x0: int = col * PIECE_SIZE + 3
        y0: int = row * PIECE_SIZE + 3
        x1: int = x0 + PIECE_SIZE - 6
        y1: int = y0 + PIECE_SIZE - 6
        draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=color)
    return img


def generate_target() -> Image.Image:
    """
    Генерирует изображение «Мишень» — концентрические кольца.

    Returns:
        PIL.Image размером IMAGE_SIZE × IMAGE_SIZE.
    """
    img: Image.Image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), (30, 30, 80))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)
    cx: int = IMAGE_SIZE // 2
    cy: int = IMAGE_SIZE // 2
    ring_colors: List[Tuple[int, int, int]] = [
        (200, 40, 40),
        (240, 240, 240),
        (200, 40, 40),
        (240, 240, 240),
        (200, 40, 40),
        (240, 240, 240),
        (200, 40, 40),
        (255, 215, 0),
    ]
    max_r: int = IMAGE_SIZE // 2 - 5
    for idx, color in enumerate(ring_colors):
        r: int = max_r - idx * (max_r // len(ring_colors))
        if r < 5:
            r = 5
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            fill=color,
        )
    return img


def generate_numbers() -> Image.Image:
    """
    Генерирует изображение «Числа» — ячейки с номерами 1–9.

    Returns:
        PIL.Image размером IMAGE_SIZE × IMAGE_SIZE.
    """
    bg_colors: List[Tuple[int, int, int]] = [
        (180, 50, 50),
        (50, 140, 50),
        (50, 60, 180),
        (200, 170, 30),
        (160, 50, 160),
        (30, 160, 160),
        (200, 110, 30),
        (100, 50, 170),
        (50, 130, 80),
    ]
    img: Image.Image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), (40, 40, 40))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)
    font: ImageFont.ImageFont = _try_load_font(48)

    for i in range(NUM_PIECES):
        row: int = i // GRID_SIZE
        col: int = i % GRID_SIZE
        x0: int = col * PIECE_SIZE
        y0: int = row * PIECE_SIZE
        # Фон ячейки
        draw.rectangle(
            [x0 + 2, y0 + 2, x0 + PIECE_SIZE - 2, y0 + PIECE_SIZE - 2],
            fill=bg_colors[i],
        )
        # Номер
        text: str = str(i + 1)
        bbox: Tuple[int, int, int, int] = draw.textbbox((0, 0), text, font=font)
        tw: int = bbox[2] - bbox[0]
        th: int = bbox[3] - bbox[1]
        tx: int = x0 + (PIECE_SIZE - tw) // 2
        ty: int = y0 + (PIECE_SIZE - th) // 2 - 4
        draw.text((tx, ty), text, fill=(255, 255, 255), font=font)
    return img


def generate_sunset() -> Image.Image:
    """
    Генерирует изображение «Закат» — упрощённый пейзаж.

    Returns:
        PIL.Image размером IMAGE_SIZE × IMAGE_SIZE.
    """
    img: Image.Image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)

    # Небо — градиент от тёмно-синего к оранжевому
    horizon_y: int = int(IMAGE_SIZE * 0.7)
    for y in range(horizon_y):
        ratio: float = y / horizon_y
        r: int = int(20 + 235 * ratio)
        g: int = int(15 + 100 * ratio)
        b: int = int(80 + 40 * (1 - ratio))
        draw.line([(0, y), (IMAGE_SIZE - 1, y)], fill=(r, g, b))

    # Солнце
    sun_cx: int = IMAGE_SIZE // 2
    sun_cy: int = horizon_y - 30
    sun_r: int = 40
    draw.ellipse(
        [sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r],
        fill=(255, 220, 50),
    )
    # Свечение вокруг солнца
    for offset in range(5, 25, 5):
        draw.ellipse(
            [
                sun_cx - sun_r - offset,
                sun_cy - sun_r - offset,
                sun_cx + sun_r + offset,
                sun_cy + sun_r + offset,
            ],
            outline=(255, 180, 50),
        )

    # Земля
    draw.rectangle(
        [0, horizon_y, IMAGE_SIZE - 1, IMAGE_SIZE - 1],
        fill=(34, 80, 34),
    )
    # Полоска земли другого оттенка
    draw.rectangle(
        [0, horizon_y, IMAGE_SIZE - 1, horizon_y + 15],
        fill=(50, 110, 40),
    )

    return img


# Словарь генераторов по номеру варианта
_GENERATORS: Dict[int, Callable[[], Image.Image]] = {
    0: generate_rainbow,
    1: generate_color_grid,
    2: generate_target,
    3: generate_numbers,
    4: generate_sunset,
}

# Кэш фрагментов (чтобы не генерировать повторно)
_pieces_cache: Dict[int, List[Image.Image]] = {}


def split_image(img: Image.Image) -> List[Image.Image]:
    """
    Разрезает изображение на GRID_SIZE × GRID_SIZE фрагментов.

    Args:
        img: Исходное изображение размером IMAGE_SIZE × IMAGE_SIZE.

    Returns:
        Список из NUM_PIECES изображений размером PIECE_SIZE × PIECE_SIZE.

    Raises:
        ValueError: Если размер изображения не соответствует ожидаемому.
    """
    if img.size != (IMAGE_SIZE, IMAGE_SIZE):
        raise ValueError(
            f"Ожидался размер {IMAGE_SIZE}×{IMAGE_SIZE}, "
            f"получен {img.size[0]}×{img.size[1]}"
        )
    pieces: List[Image.Image] = []
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            box: Tuple[int, int, int, int] = (
                col * PIECE_SIZE,
                row * PIECE_SIZE,
                (col + 1) * PIECE_SIZE,
                (row + 1) * PIECE_SIZE,
            )
            piece: Image.Image = img.crop(box).copy()
            pieces.append(piece)
    return pieces


def get_puzzle_pieces(variant: int) -> List[Image.Image]:
    """
    Возвращает 9 фрагментов для заданного варианта пазла.

    Использует кэш: при первом обращении генерирует изображение
    и разрезает его, при повторных — возвращает из кэша.

    Args:
        variant: Номер варианта (0 … NUM_VARIANTS-1).

    Returns:
        Список из 9 изображений PIL.

    Raises:
        ValueError: Если номер варианта вне допустимого диапазона.
    """
    if variant < 0 or variant >= NUM_VARIANTS:
        raise ValueError(
            f"Недопустимый вариант: {variant}. "
            f"Допустимо 0–{NUM_VARIANTS - 1}."
        )
    if variant not in _pieces_cache:
        generator: Callable[[], Image.Image] = _GENERATORS[variant]
        full_image: Image.Image = generator()
        _pieces_cache[variant] = split_image(full_image)
    return _pieces_cache[variant]


def create_empty_image() -> Image.Image:
    """
    Создаёт изображение пустой ячейки (серый квадрат с рамкой).

    Returns:
        PIL.Image размером PIECE_SIZE × PIECE_SIZE.
    """
    img: Image.Image = Image.new("RGB", (PIECE_SIZE, PIECE_SIZE), (210, 210, 215))
    draw: ImageDraw.ImageDraw = ImageDraw.Draw(img)
    draw.rectangle(
        [2, 2, PIECE_SIZE - 3, PIECE_SIZE - 3],
        outline=(170, 170, 175),
        width=2,
    )
    # Маленький крестик в центре для обозначения пустой ячейки
    cx: int = PIECE_SIZE // 2
    cy: int = PIECE_SIZE // 2
    draw.line([(cx - 10, cy), (cx + 10, cy)], fill=(180, 180, 185), width=1)
    draw.line([(cx, cy - 10), (cx, cy + 10)], fill=(180, 180, 185), width=1)
    return img


# ====================== УПРАВЛЕНИЕ РЕКОРДАМИ ======================


def load_records() -> Dict[str, List[Dict[str, object]]]:
    """
    Загружает рекорды из JSON-файла.

    Returns:
        Словарь: ключ — строковый номер варианта,
        значение — список записей {'time': float, 'date': str}.
        При ошибке чтения возвращает пустой словарь.
    """
    if not os.path.exists(RECORDS_FILE):
        return {str(i): [] for i in range(NUM_VARIANTS)}
    try:
        with open(RECORDS_FILE, "r", encoding="utf-8") as f:
            data: dict = json.load(f)
        # Валидация структуры
        if not isinstance(data, dict):
            raise ValueError("Ожидался объект JSON")
        # Убедимся, что все варианты присутствуют
        result: Dict[str, List[Dict[str, object]]] = {}
        for i in range(NUM_VARIANTS):
            key: str = str(i)
            if key in data and isinstance(data[key], list):
                result[key] = data[key]
            else:
                result[key] = []
        return result
    except (json.JSONDecodeError, ValueError, IOError) as e:
        print(f"Предупреждение: не удалось загрузить рекорды ({e}). "
              f"Создаётся новый файл.")
        return {str(i): [] for i in range(NUM_VARIANTS)}


def save_records(records: Dict[str, List[Dict[str, object]]]) -> None:
    """
    Сохраняет рекорды в JSON-файл.

    Args:
        records: Словарь рекордов.

    Raises:
        IOError: При ошибке записи файла.
    """
    try:
        with open(RECORDS_FILE, "w", encoding="utf-8") as f:
            json.dump(records, f, ensure_ascii=False, indent=2)
    except IOError as e:
        raise IOError(f"Не удалось сохранить рекорды: {e}")


def add_record(
    records: Dict[str, List[Dict[str, object]]],
    variant: int,
    elapsed: float,
) -> None:
    """
    Добавляет новый рекорд и сортирует список по времени.

    Args:
        records: Словарь рекордов (модифицируется).
        variant: Номер варианта.
        elapsed: Время прохождения в секундах.
    """
    key: str = str(variant)
    if key not in records:
        records[key] = []
    record: Dict[str, object] = {
        "time": round(elapsed, 1),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    records[key].append(record)
    records[key].sort(key=lambda r: r["time"])  # type: ignore


def format_time(seconds: float) -> str:
    """
    Форматирует время в строку MM:SS.d.

    Args:
        seconds: Время в секундах.

    Returns:
        Строка формата «MM:SS.d».
    """
    minutes: int = int(seconds // 60)
    secs: float = seconds % 60
    return f"{minutes:02d}:{secs:04.1f}"


# ======================== ОКНО ГЛАВНОГО МЕНЮ ========================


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
        # Очистка окна
        for widget in self._root.winfo_children():
            widget.destroy()

        self._root.title("Игра «Паззлы»")
        self._root.geometry("420x350")
        self._root.resizable(False, False)
        self._root.configure(bg="#2c3e50")

        # Заголовок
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

        # Кнопки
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
            command=self._start_new_game,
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

    def _start_new_game(self) -> None:
        """Запускает новую игру со случайным вариантом."""
        variant: int = random.randint(0, NUM_VARIANTS - 1)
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
        # Перезагрузим рекорды (могли измениться)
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


# ============================ ОКНО ИГРЫ ============================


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
        self._variant: int = variant
        self._records: Dict[str, List[Dict[str, object]]] = records
        self._on_close: Callable[[], None] = on_close

        # Состояние игры
        self._game_active: bool = True
        self._expected_piece: int = 0  # Индекс следующего ожидаемого фрагмента
        self._placed_pieces: set = set()  # Уже размещённые фрагменты
        self._start_time: float = 0.0
        self._timer_id: Optional[str] = None

        # Получаем фрагменты и перемешиваем порядок
        all_pieces: List[Image.Image] = get_puzzle_pieces(variant)
        self._shuffled_order: List[int] = list(range(NUM_PIECES))
        random.shuffle(self._shuffled_order)

        # PhotoImage-объекты (храним ссылки, чтобы GC не удалил)
        self._piece_photos: List[ImageTk.PhotoImage] = []
        self._empty_photo: ImageTk.PhotoImage = ImageTk.PhotoImage(
            create_empty_image()
        )

        for piece_img in all_pieces:
            self._piece_photos.append(ImageTk.PhotoImage(piece_img))

        self._setup_ui()
        self._start_timer()

    def _setup_ui(self) -> None:
        """Создаёт виджеты окна игры."""
        self._parent.title(
            f"Паззлы — {VARIANT_NAMES[self._variant]} (вариант "
            f"{self._variant + 1})"
        )
        self._parent.geometry("700x520")
        self._parent.resizable(False, False)
        self._parent.configure(bg="#34495e")

        # === Верхняя панель ===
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

        # === Инструкция ===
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

        # === Область с полями ===
        fields_frame: tk.Frame = tk.Frame(self._parent, bg="#34495e")
        fields_frame.pack(pady=5)

        # --- Левое поле: сборка ---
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

        # Метки левого поля (изначально пустые)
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

        # --- Правое поле: фрагменты ---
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

        # Метки правого поля (фрагменты, привязанные к щелчку)
        self._right_cells: List[tk.Label] = []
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
            # Привязка щелчка: передаём индекс фрагмента (piece_idx)
            cell.bind(
                "<Button-1>",
                lambda event, p_idx=piece_idx, c=cell:
                    self._on_piece_clicked(p_idx, c),
            )
            # Визуальный эффект при наведении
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

        # === Нижние кнопки ===
        btn_frame: tk.Frame = tk.Frame(self._parent, bg="#34495e")
        btn_frame.pack(pady=15)

        btn_config: dict = {
            "font": ("Arial", 11, "bold"),
            "width": 15,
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
        btn_restart.pack(side="left", padx=10)

        btn_records: tk.Button = tk.Button(
            btn_frame,
            text="🏆 Рекорды",
            command=self._open_records,
            bg="#2980b9",
            fg="white",
            activebackground="#3498db",
            **btn_config,
        )
        btn_records.pack(side="left", padx=10)

        btn_menu: tk.Button = tk.Button(
            btn_frame,
            text="🏠 Меню",
            command=self._go_to_menu,
            bg="#7f8c8d",
            fg="white",
            activebackground="#95a5a6",
            **btn_config,
        )
        btn_menu.pack(side="left", padx=10)

        # Номер следующего ожидаемого фрагмента (подсказка)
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
            return  # Фрагмент уже размещён

        if piece_idx == self._expected_piece:
            # Правильный выбор!
            self._placed_pieces.add(piece_idx)

            # Размещаем фрагмент в левом поле
            self._left_cells[piece_idx].config(
                image=self._piece_photos[piece_idx]
            )

            # «Убираем» фрагмент из правого поля
            cell.config(image=self._empty_photo, relief="solid",
                        cursor="arrow")
            # Убираем привязки щелчка
            cell.unbind("<Button-1>")
            cell.unbind("<Enter>")
            cell.unbind("<Leave>")

            self._expected_piece += 1

            # Обновляем подсказку
            if self._expected_piece < NUM_PIECES:
                self._hint_label.config(
                    text=f"Следующий: фрагмент "
                         f"№{self._expected_piece + 1}"
                )
            else:
                self._hint_label.config(text="Все фрагменты размещены!")

            # Проверка победы
            if self._expected_piece == NUM_PIECES:
                self._game_won()
        else:
            # Ошибка!
            self._game_lost(piece_idx)

    def _game_won(self) -> None:
        """Обрабатывает победу: останавливает таймер, сохраняет рекорд."""
        self._game_active = False
        self._stop_timer()

        elapsed: float = time.time() - self._start_time
        time_str: str = format_time(elapsed)

        # Сохраняем рекорд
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

        expected: int = self._expected_piece + 1
        clicked: int = wrong_piece + 1

        # Подсветим ошибочную ячейку красным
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
            pass  # Окно закрыто

    def _restart_game(self) -> None:
        """Перезапускает игру (новый случайный вариант)."""
        self._stop_timer()
        self._parent.destroy()
        # Создаём новое окно игры через callback
        new_window: tk.Toplevel = tk.Toplevel(self._parent.master)
        new_window.protocol("WM_DELETE_WINDOW", self._on_close)
        variant: int = random.randint(0, NUM_VARIANTS - 1)
        GameWindow(
            parent=new_window,
            variant=variant,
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


# ====================== ОКНО РЕКОРДОВ ======================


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
        self._update_table(0)  # По умолчанию — первый вариант

    def _setup_ui(self) -> None:
        """Создаёт виджеты окна рекордов."""
        self._parent.title("🏆 Рекорды")
        self._parent.geometry("450x420")
        self._parent.resizable(False, False)
        self._parent.configure(bg="#2c3e50")

        # Заголовок
        title: tk.Label = tk.Label(
            self._parent,
            text="Таблица рекордов",
            font=("Arial", 18, "bold"),
            fg="#f1c40f",
            bg="#2c3e50",
        )
        title.pack(pady=(15, 10))

        # Выбор варианта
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

        # Таблица рекордов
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

        # Стили для Treeview
        style: ttk.Style = ttk.Style()
        style.configure("Treeview", font=("Arial", 11), rowheight=25)
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))

        scrollbar: ttk.Scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self._tree.yview
        )
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Кнопка закрытия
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
        # Очистка таблицы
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


# ========================== ТОЧКА ВХОДА ==========================


def main() -> None:
    """
    Главная функция приложения.

    Создаёт корневое окно tkinter и запускает главное меню.
    """
    try:
        root: tk.Tk = tk.Tk()
        root.title("Игра «Паззлы»")

        # Центрирование окна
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