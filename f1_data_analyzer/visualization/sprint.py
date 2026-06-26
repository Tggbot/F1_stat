"""
Графики для спринта (S) и квалификации спринта (SQ).

Спринт — это комбинация графиков квалификации и гонки (сокращённый набор).
"""

from fastf1.core import Session
from typing import Optional

from utils.i18n import I18n
from visualization import qualifying
from visualization import race


def plot_sprint_results(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Результаты спринта (как квалификация, но с результатами гонки).

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    # Для спринта используем график результатов квалификации
    # (сортировка по финишному порядку)
    return qualifying.plot_qualifying_results(session, output_dir, i18n, show)


def plot_position_changes(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Изменение позиций в спринте.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    return race.plot_position_changes(session, output_dir, i18n, show)


def plot_lap_time_distribution(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Распределение времени кругов в спринте.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    return race.plot_lap_time_distribution(session, output_dir, i18n, show)


def plot_team_pace(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Темп команд в спринте.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    return race.plot_team_pace(session, output_dir, i18n, show)