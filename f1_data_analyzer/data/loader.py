"""
Модуль загрузки данных сессии F1.
Обеспечивает однократную полную загрузку всех данных.
"""

import os
import fastf1
from fastf1.core import Session
from typing import Optional, Dict, Any

from utils.helpers import session_data_loaded

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "cache")


def setup_cache(cache_dir: Optional[str] = None) -> str:
    """
    Настраивает кэширование FastF1.

    Args:
        cache_dir: Путь к директории кэша. Если None, используется './cache'

    Returns:
        Путь к директории кэша
    """
    if cache_dir is None:
        cache_dir = CACHE_DIR

    os.makedirs(cache_dir, exist_ok=True)
    fastf1.Cache.enable_cache(cache_dir)
    return cache_dir


def load_session_data(
    year: int,
    gp_name: str,
    session_type: str,
    cache_dir: Optional[str] = None,
) -> Session:
    """
    Загружает все данные сессии однократно.

    Загружает: laps, telemetry, weather, messages, track_status, session_status.

    Args:
        year: Год Гран При
        gp_name: Название Гран При (например, 'Monaco', 'Bahrain')
        session_type: Тип сессии ('FP1', 'FP2', 'FP3', 'Q', 'R', 'S', 'SQ')
        cache_dir: Путь к директории кэша

    Returns:
        Объект Session с полными данными

    Raises:
        ValueError: Если сессия не найдена
        RuntimeError: Если не удалось загрузить данные
    """
    # Настраиваем кэш
    setup_cache(cache_dir)

    # Получаем сессию
    try:
        session = fastf1.get_session(year, gp_name, session_type)
    except Exception as e:
        raise ValueError(f"Session not found: {year} {gp_name} ({session_type})") from e

    # Загружаем все данные однократно
    try:
        session.load(
            laps=True,
            telemetry=True,
            weather=True,
            messages=True,
        )
    except Exception as e:
        raise RuntimeError(f"Failed to load session data: {e}") from e

    return session


def get_session_summary(session: Session) -> Dict[str, Any]:
    """
    Возвращает словарь с базовой информацией о сессии.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        Словарь с информацией о сессии
    """
    summary = {
        "event_name": session.event["EventName"] if hasattr(session, "event") else "Unknown",
        "event_official_name": session.event["OfficialEventName"] if hasattr(session, "event") else "",
        "year": session.event.year if hasattr(session, "event") else "",
        "session_type": session.name if hasattr(session, "name") else "",
        "session_date": session.date if hasattr(session, "date") else None,
        "location": session.event["Location"] if hasattr(session, "event") else "",
        "country": session.event["Country"] if hasattr(session, "event") else "",
    }

    # Количество пилотов
    if session_data_loaded(session, "results"):
        summary["n_drivers"] = len(session.results)
    elif session_data_loaded(session, "laps"):
        summary["n_drivers"] = session.laps["DriverNumber"].nunique()
    else:
        summary["n_drivers"] = 0

    # Количество кругов
    if session_data_loaded(session, "laps"):
        summary["n_laps"] = session.laps["LapNumber"].max()
    else:
        summary["n_laps"] = 0

    # Погодные условия (берём средние из первых записей)
    if session_data_loaded(session, "weather_data") and not session.weather_data.empty:
        weather = session.weather_data.iloc[0]
        summary["weather_available"] = True
        summary["air_temp"] = weather.get("AirTemp", "N/A")
        summary["track_temp"] = weather.get("TrackTemp", "N/A")
        summary["humidity"] = weather.get("Humidity", "N/A")
        summary["wind_speed"] = weather.get("WindSpeed", "N/A")
    else:
        summary["weather_available"] = False

    return summary


def get_available_years() -> list:
    """
    Возвращает список доступных годов для анализа.

    Returns:
        Список годов (int)
    """
    import datetime
    current_year = datetime.datetime.now().year
    # F1 data available from 2018 onwards with FastF1
    return list(range(2018, current_year + 1))