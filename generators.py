"""
Модуль для генерации изображений пазлов.
"""

import colorsys
from typing import List, Dict, Tuple, Callable, Optional

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit(
        "Ошибка: библиотека Pillow не установлена.\n"
        "Выполните: pip install Pillow"
    )

from constants import (
    PIECE_SIZE,
    GRID_SIZE,
    NUM_PIECES,
    IMAGE_SIZE,
    NUM_VARIANTS,
    CUSTOM_VARIANT_INDEX,
)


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
        (220, 50, 50),
        (50, 180, 50),
        (50, 80, 220),
        (240, 200, 40),
        (200, 50, 200),
        (40, 200, 200),
        (240, 140, 40),
        (140, 60, 200),
        (60, 160, 100),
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
        draw.rectangle(
            [x0 + 2, y0 + 2, x0 + PIECE_SIZE - 2, y0 + PIECE_SIZE - 2],
            fill=bg_colors[i],
        )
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

    horizon_y: int = int(IMAGE_SIZE * 0.7)
    for y in range(horizon_y):
        ratio: float = y / horizon_y
        r: int = int(20 + 235 * ratio)
        g: int = int(15 + 100 * ratio)
        b: int = int(80 + 40 * (1 - ratio))
        draw.line([(0, y), (IMAGE_SIZE - 1, y)], fill=(r, g, b))

    sun_cx: int = IMAGE_SIZE // 2
    sun_cy: int = horizon_y - 30
    sun_r: int = 40
    draw.ellipse(
        [sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r],
        fill=(255, 220, 50),
    )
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

    draw.rectangle(
        [0, horizon_y, IMAGE_SIZE - 1, IMAGE_SIZE - 1],
        fill=(34, 80, 34),
    )
    draw.rectangle(
        [0, horizon_y, IMAGE_SIZE - 1, horizon_y + 15],
        fill=(50, 110, 40),
    )

    return img

def load_custom_image(file_path: str) -> List[Image.Image]:
    """
    Загружает пользовательское изображение, приводит его к нужному размеру,
    разрезает на 9 фрагментов и сохраняет в кэш.

    Args:
        file_path: Путь к файлу изображения.

    Returns:
        Список из 9 изображений PIL размером PIECE_SIZE × PIECE_SIZE.

    Raises:
        FileNotFoundError: Если файл не найден.
        ValueError: Если файл не является изображением или не может быть прочитан.
    """
    try:
        img: Image.Image = Image.open(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    except Exception as e:
        raise ValueError(f"Не удалось открыть файл: {e}")

    # Проверка, что это действительно изображение
    try:
        img.verify()
    except Exception as e:
        raise ValueError(f"Файл не является корректным изображением: {e}")

    # Повторно открываем (после verify() объект нужно переоткрыть)
    img = Image.open(file_path)

    # Конвертируем в RGB (на случай RGBA, P и т.д.)
    if img.mode != "RGB":
        img = img.convert("RGB")

    # Приводим к нужному размеру с сохранением пропорций (cover)
    img = _resize_cover(img, IMAGE_SIZE, IMAGE_SIZE)

    # Разрезаем и кладём в кэш
    pieces: List[Image.Image] = split_image(img)
    _pieces_cache[CUSTOM_VARIANT_INDEX] = pieces

    return pieces


def _resize_cover(img: Image.Image, width: int, height: int) -> Image.Image:
    """
    Масштабирует изображение так, чтобы оно полностью покрыло
    заданную область (как CSS background-size: cover),
    и обрезает лишнее по центру.

    Args:
        img: Исходное изображение.
        width: Целевая ширина.
        height: Целевая высота.

    Returns:
        Обрезанное и масштабированное изображение.
    """
    src_w: int = img.width
    src_h: int = img.height

    # Коэффициент масштабирования (больший из двух, чтобы покрыть)
    scale: float = max(width / src_w, height / src_h)
    new_w: int = int(src_w * scale)
    new_h: int = int(src_h * scale)

    # Ресайз с хорошим качеством
    img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    # Обрезка по центру
    left: int = (new_w - width) // 2
    top: int = (new_h - height) // 2
    right: int = left + width
    bottom: int = top + height

    return img.crop((left, top, right, bottom))


# Словарь генераторов по номеру варианта
_GENERATORS: Dict[int, Callable[[], Image.Image]] = {
    0: generate_rainbow,
    1: generate_color_grid,
    2: generate_target,
    3: generate_numbers,
    4: generate_sunset,
}

# Кэш фрагментов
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

    Args:
        variant: Номер варианта (0 … NUM_VARIANTS-1).

    Returns:
        Список из 9 изображений PIL.

    Raises:
        ValueError: Если номер варианта вне допустимого диапазона.
    """
    from constants import NUM_VARIANTS
    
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
    cx: int = PIECE_SIZE // 2
    cy: int = PIECE_SIZE // 2
    draw.line([(cx - 10, cy), (cx + 10, cy)], fill=(180, 180, 185), width=1)
    draw.line([(cx, cy - 10), (cx, cy + 10)], fill=(180, 180, 185), width=1)
    return img