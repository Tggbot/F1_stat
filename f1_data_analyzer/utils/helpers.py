"""
Вспомогательные функции для форматирования и обработки данных.
"""

from datetime import timedelta
from typing import Optional, Any


def format_timedelta(td: Optional[timedelta]) -> str:
    """
    Форматирует timedelta в строку вида '1:23.456'.

    Args:
        td: Временной промежуток

    Returns:
        Отформатированная строка времени
    """
    if td is None or pd.isna(td):
        return "N/A"

    total_seconds = td.total_seconds()
    minutes = int(total_seconds // 60)
    seconds = total_seconds % 60

    if minutes > 0:
        return f"{minutes}:{seconds:06.3f}"
    else:
        return f"{seconds:06.3f}"


def format_gap(seconds: Optional[float]) -> str:
    """
    Форматирует отставание в секундах.

    Args:
        seconds: Отставание в секундах

    Returns:
        Строка вида '+1.234'
    """
    if seconds is None:
        return "N/A"
    return f"+{seconds:.3f}"


def lap_time_to_seconds(lap_time) -> Optional[float]:
    """
    Преобразует время круга в секунды (float).

    Args:
        lap_time: Время круга (timedelta или число)

    Returns:
        Время в секундах или None
    """
    if lap_time is None:
        return None
    if isinstance(lap_time, timedelta):
        return lap_time.total_seconds()
    try:
        return float(lap_time)
    except (ValueError, TypeError):
        return None


def seconds_to_lap_time(seconds: float) -> str:
    """
    Преобразует секунды в строку времени круга.

    Args:
        seconds: Время в секундах

    Returns:
        Строка вида '1:23.456'
    """
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes > 0:
        return f"{minutes}:{secs:06.3f}"
    return f"{secs:06.3f}"


def safe_get(data, *keys, default="N/A"):
    """
    Безопасное получение значения из вложенных структур.

    Args:
        data: Словарь или объект
        *keys: Ключи для последовательного доступа
        default: Значение по умолчанию

    Returns:
        Значение или default
    """
    current = data
    for key in keys:
        try:
            if isinstance(current, dict):
                current = current.get(key)
            else:
                current = getattr(current, key, None)
            if current is None:
                return default
        except (AttributeError, KeyError, TypeError, IndexError):
            return default
    return current


def get_session_type_display(session_type: str, i18n) -> str:
    """
    Возвращает человекочитаемое название типа сессии.

    Args:
        session_type: Тип сессии (FP1, FP2, FP3, Q, R, S, SQ)
        i18n: Объект интернационализации

    Returns:
        Название сессии
    """
    mapping = {
        "FP1": i18n.t("session_fp1"),
        "FP2": i18n.t("session_fp2"),
        "FP3": i18n.t("session_fp3"),
        "Q": i18n.t("session_q"),
        "R": i18n.t("session_r"),
        "S": i18n.t("session_s"),
        "SQ": i18n.t("session_sq"),
    }
    return mapping.get(session_type, session_type)


def truncate_name(name: str, max_len: int = 15) -> str:
    """
    Обрезает длинное имя до указанной длины.

    Args:
        name: Исходное имя
        max_len: Максимальная длина

    Returns:
        Обрезанное имя
    """
    if len(name) > max_len:
        return name[: max_len - 3] + "..."
    return name


import pandas as pd


def session_data_loaded(session, attr_name: str) -> bool:
    """
    Проверяет, загружены ли данные сессии FastF1 для указанного атрибута.

    В FastF1 v3.7.0 свойства (property) сессии (results, laps, weather_data и т.д.)
    выбрасывают DataNotLoadedError, если данные не были загружены.
    hasattr() не работает корректно, так как property существует в классе всегда.
    Эта функция проверяет наличие внутреннего атрибута _<attr_name>.

    Args:
        session: Объект Session FastF1
        attr_name: Имя свойства (например, 'results', 'laps', 'weather_data')

    Returns:
        True если данные загружены, False в противном случае
    """
    internal_attr = f"_{attr_name}"
    return hasattr(session, internal_attr) and getattr(session, internal_attr, None) is not None