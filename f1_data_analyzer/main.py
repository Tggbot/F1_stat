#!/usr/bin/env python3
"""
F1 Data Analyzer — точка входа в программу.

Сбор, систематизация и визуализация данных Формулы 1.
"""

import os
import sys
from typing import Optional

from utils.i18n import I18n
from data.loader import load_session_data, setup_cache
from reports.summary import print_summary
from reports.exporter import export_all
from visualization.base import setup_plotting
from ui.cli import (
    select_language,
    select_year,
    select_grand_prix,
    select_session_type,
    ask_continue,
    wait_for_enter,
)


# Директория для выходных данных
OUTPUT_BASE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def get_output_dir(year: int, gp_name: str, session_type: str) -> str:
    """
    Формирует путь к директории для сохранения результатов.

    Args:
        year: Год
        gp_name: Название Гран При
        session_type: Тип сессии

    Returns:
        Путь к директории
    """
    # Очищаем имя Гран При для использования в пути
    safe_gp = gp_name.replace(" ", "_").replace("/", "_")
    dir_name = f"{year}_{safe_gp}_{session_type}"
    return os.path.join(OUTPUT_BASE_DIR, dir_name)


def run_qualifying(session, output_dir: str, i18n: I18n):
    """
    Запускает построение графиков для квалификации.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
    """
    from visualization.qualifying import (
        plot_qualifying_results,
        plot_sector_comparison,
        plot_qualifying_progress,
        plot_delta_time,
    )
    from visualization.telemetry import plot_speed_trace

    print(f"\n{i18n.t('building_charts')}")

    plot_qualifying_results(session, output_dir, i18n)
    plot_sector_comparison(session, output_dir, i18n)
    plot_qualifying_progress(session, output_dir, i18n)
    plot_delta_time(session, output_dir, i18n)
    plot_speed_trace(session, output_dir, i18n)


def run_race(session, output_dir: str, i18n: I18n):
    """
    Запускает построение графиков для гонки.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
    """
    from visualization.race import (
        plot_position_changes,
        plot_pit_strategy,
        plot_lap_time_distribution,
        plot_team_pace,
        plot_gap_to_leader,
        plot_teammate_comparison,
    )
    from visualization.telemetry import plot_speed_trace

    print(f"\n{i18n.t('building_charts')}")

    plot_position_changes(session, output_dir, i18n)
    plot_pit_strategy(session, output_dir, i18n)
    plot_lap_time_distribution(session, output_dir, i18n)
    plot_team_pace(session, output_dir, i18n)
    plot_gap_to_leader(session, output_dir, i18n)
    plot_teammate_comparison(session, output_dir, i18n)
    plot_speed_trace(session, output_dir, i18n)


def run_practice(session, output_dir: str, i18n: I18n):
    """
    Запускает построение графиков для тренировки.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
    """
    from visualization.practice import (
        plot_lap_time_distribution,
        plot_fastest_lap_comparison,
        plot_team_pace,
        plot_lap_progression,
    )
    from visualization.telemetry import plot_speed_trace

    print(f"\n{i18n.t('building_charts')}")

    plot_lap_time_distribution(session, output_dir, i18n)
    plot_fastest_lap_comparison(session, output_dir, i18n)
    plot_team_pace(session, output_dir, i18n)
    plot_lap_progression(session, output_dir, i18n)
    plot_speed_trace(session, output_dir, i18n)


def run_sprint(session, output_dir: str, i18n: I18n):
    """
    Запускает построение графиков для спринта.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
    """
    from visualization.sprint import (
        plot_sprint_results,
        plot_position_changes,
        plot_lap_time_distribution,
        plot_team_pace,
    )
    from visualization.telemetry import plot_speed_trace

    print(f"\n{i18n.t('building_charts')}")

    plot_sprint_results(session, output_dir, i18n)
    plot_position_changes(session, output_dir, i18n)
    plot_lap_time_distribution(session, output_dir, i18n)
    plot_team_pace(session, output_dir, i18n)
    plot_speed_trace(session, output_dir, i18n)


def main():
    """
    Основная функция программы.
    """
    # Выбор языка
    i18n = select_language()

    # Настройка графики
    setup_plotting(i18n)

    # Настройка кэша
    setup_cache()

    while True:
        # Выбор года
        year = select_year(i18n)

        # Выбор Гран При
        gp_name, events = select_grand_prix(year, i18n)

        # Выбор типа сессии
        session_type = select_session_type(i18n, events, gp_name)

        # Формируем директорию для вывода
        output_dir = get_output_dir(year, gp_name, session_type)

        print(f"\n{i18n.t('loading_session')}")

        try:
            # Загрузка данных
            session = load_session_data(year, gp_name, session_type)

            print(f"{i18n.t('processing_data')}")

            # Вывод сводки
            print_summary(session, i18n)

            # Экспорт данных
            export_all(session, output_dir, i18n)

            # Построение графиков в зависимости от типа сессии
            if session_type == "Q":
                run_qualifying(session, output_dir, i18n)
            elif session_type == "R":
                run_race(session, output_dir, i18n)
            elif session_type in ("FP1", "FP2", "FP3"):
                run_practice(session, output_dir, i18n)
            elif session_type in ("S", "SQ"):
                run_sprint(session, output_dir, i18n)
            else:
                print(f"  {i18n.t('error_no_data')}")

            print(f"\n{i18n.t('done')}")
            print(f"{i18n.t('output_dir', dir=output_dir)}")

        except ValueError as e:
            print(f"\n{i18n.t('error')}: {e}")
        except RuntimeError as e:
            print(f"\n{i18n.t('error')}: {e}")
        except Exception as e:
            print(f"\n{i18n.t('error')}: {i18n.t('error_loading')} — {e}")

        # Спрашиваем, хочет ли пользователь продолжить
        wait_for_enter(i18n)
        if not ask_continue(i18n):
            break


if __name__ == "__main__":
    main()