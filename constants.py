"""
Модуль содержит все константы игры.
"""

from typing import List

# Размеры
PIECE_SIZE: int = 100          # Размер одного фрагмента (px)
GRID_SIZE: int = 3             # Сетка 3×3
NUM_PIECES: int = GRID_SIZE * GRID_SIZE  # 9 фрагментов
IMAGE_SIZE: int = PIECE_SIZE * GRID_SIZE  # 300×300

# ИЗМЕНЕНО: теперь 6 вариантов (5 встроенных + 1 пользовательский)
NUM_VARIANTS: int = 6

# ИЗМЕНЕНО: индекс пользовательского варианта
CUSTOM_VARIANT_INDEX: int = 5

# Таймер
TIMER_INTERVAL_MS: int = 100   # Интервал обновления таймера (мс)

# Файлы
RECORDS_FILE: str = "records.json"

# ИЗМЕНЕНО: добавлено шестое имя
VARIANT_NAMES: List[str] = [
    "Радуга",
    "Цветная сетка",
    "Мишень",
    "Числа",
    "Закат",
    "Моя картинка",
]

# Поддерживаемые форматы изображений
SUPPORTED_IMAGE_FORMATS: tuple = (
    ("Изображения", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.webp"),
    ("PNG", "*.png"),
    ("JPEG", "*.jpg;*.jpeg"),
    ("BMP", "*.bmp"),
    ("GIF", "*.gif"),
    ("Все файлы", "*.*"),
)