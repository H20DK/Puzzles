"""
Модуль для работы с рекордами (загрузка, сохранение, добавление).
"""

import json
import os
from datetime import datetime
from typing import Dict, List

from constants import NUM_VARIANTS, RECORDS_FILE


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
        if not isinstance(data, dict):
            raise ValueError("Ожидался объект JSON")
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
        "date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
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