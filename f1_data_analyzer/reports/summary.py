"""
Модуль формирования текстовых сводок по сессиям F1.
"""

import pandas as pd
from fastf1.core import Session
from typing import Optional

from utils.i18n import I18n
from utils.helpers import (
    format_timedelta,
    format_gap,
    seconds_to_lap_time,
    session_data_loaded,
)
from data import processor


def print_session_summary(session: Session, i18n: I18n):
    """
    Выводит общую информацию о сессии.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    print(f"\n{'=' * 60}")
    print(f"  {i18n.t('summary_title')}")
    print(f"{'=' * 60}")

    # Информация о событии
    print(f"\n--- {i18n.t('event_info')} ---")
    event_name = session.event["EventName"] if hasattr(session, "event") else "Unknown"
    year = session.event.year if hasattr(session, "event") else ""
    session_name = session.name if hasattr(session, "name") else ""

    print(f"{i18n.t('gp_name')}: {event_name}")
    print(f"{i18n.t('year')}: {year}")
    print(f"{i18n.t('session_type')}: {session_name}")

    if hasattr(session, "date") and session.date:
        print(f"{i18n.t('session_date')}: {session.date}")

    # Погода
    if session_data_loaded(session, "weather_data") and not session.weather_data.empty:
        weather = session.weather_data.iloc[0]
        print(f"\n--- {i18n.t('weather')} ---")
        if "AirTemp" in weather:
            print(f"{i18n.t('air_temp')}: {weather['AirTemp']}{i18n.t('unit_celsius')}")
        if "TrackTemp" in weather:
            print(f"{i18n.t('track_temp')}: {weather['TrackTemp']}{i18n.t('unit_celsius')}")
        if "Humidity" in weather:
            print(f"{i18n.t('humidity')}: {weather['Humidity']}{i18n.t('unit_percent')}")
        if "WindSpeed" in weather:
            print(f"{i18n.t('wind_speed')}: {weather['WindSpeed']}{i18n.t('unit_mps')}")

    # Количество пилотов и кругов
    n_drivers = 0
    n_laps = 0

    if session_data_loaded(session, "results"):
        n_drivers = len(session.results)
    elif session_data_loaded(session, "laps"):
        n_drivers = session.laps["DriverNumber"].nunique()

    if session_data_loaded(session, "laps"):
        n_laps = session.laps["LapNumber"].max()

    print(f"\n{i18n.t('n_drivers')}: {n_drivers}")
    print(f"{i18n.t('n_laps')}: {int(n_laps) if pd.notna(n_laps) else 'N/A'}")


def print_qualifying_summary(session: Session, i18n: I18n):
    """
    Выводит сводку результатов квалификации.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    results = processor.get_qualifying_results(session)
    if results.empty:
        print(f"\n{i18n.t('error_no_data')}")
        return

    print(f"\n--- {i18n.t('qualifying_results')} ---")

    # Определяем доступные колонки времени
    time_cols = [q for q in ["Q1", "Q2", "Q3"] if q in results.columns]

    # Поул-позиция
    pole_time = None
    if "Q3" in results.columns and not results["Q3"].isna().all():
        pole_time = results["Q3"].iloc[0]
    elif "Q2" in results.columns:
        pole_time = results["Q2"].iloc[0]
    elif "Q1" in results.columns:
        pole_time = results["Q1"].iloc[0]

    if pole_time is not None:
        pole_str = format_timedelta(pole_time)
        print(f"\n{i18n.t('pole_position')}: {results['Abbreviation'].iloc[0] if 'Abbreviation' in results.columns else results['FullName'].iloc[0]} — {pole_str}")

    # Таблица топ-10
    print(f"\n{'=' * 70}")
    header = f"{i18n.t('pos'):>4} {i18n.t('driver'):<12} {i18n.t('team'):<20}"
    for q in time_cols:
        header += f" {q:<10}"
    header += f" {i18n.t('gap_to_pole'):<10}"
    print(header)
    print("-" * 70)

    for idx, (_, row) in enumerate(results.head(10).iterrows()):
        pos = int(row["Position"]) if pd.notna(row.get("Position")) else idx + 1
        driver = row.get("Abbreviation", row.get("FullName", "N/A"))[:10]
        team = row.get("TeamName", "N/A")[:18]

        line = f"{pos:>4} {driver:<12} {team:<20}"

        for q in time_cols:
            q_time = row.get(q)
            if pd.notna(q_time):
                line += f" {format_timedelta(q_time):<10}"
            else:
                line += f" {'N/A':<10}"

        # Отставание от поула
        if pole_time is not None and time_cols:
            best_q = None
            for q in reversed(time_cols):
                q_time = row.get(q)
                if pd.notna(q_time):
                    best_q = q_time
                    break
            if best_q is not None and best_q != pole_time:
                gap = best_q - pole_time
                line += f" {format_gap(gap.total_seconds()):<10}"
            else:
                line += f" {'---':<10}"

        print(line)

    print(f"{'=' * 70}")


def print_race_summary(session: Session, i18n: I18n):
    """
    Выводит сводку результатов гонки.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    results = processor.get_race_results(session)
    if results.empty:
        print(f"\n{i18n.t('error_no_data')}")
        return

    print(f"\n--- {i18n.t('race_results')} ---")

    # Победитель
    if "FullName" in results.columns and "TeamName" in results.columns:
        winner = results.iloc[0]
        print(f"\n{i18n.t('race_winner', driver=winner['FullName'], team=winner['TeamName'])}")

    # Самый быстрый круг
    fastest_laps = processor.get_fastest_laps(session)
    if not fastest_laps.empty and "LapTime" in fastest_laps.columns:
        fastest = fastest_laps.iloc[0]
        driver = fastest.get("Driver", fastest.get("DriverNumber", "N/A"))
        print(f"{i18n.t('race_fastest_lap_by', driver=driver, time=format_timedelta(fastest['LapTime']))}")

    # Таблица топ-10
    print(f"\n{'=' * 80}")
    header = (
        f"{i18n.t('pos'):>4} {i18n.t('driver'):<12} "
        f"{i18n.t('team'):<18} {i18n.t('status'):<12} "
        f"{i18n.t('pit_stops'):<10}"
    )
    print(header)
    print("-" * 80)

    for idx, (_, row) in enumerate(results.head(10).iterrows()):
        pos = int(row["Position"]) if pd.notna(row.get("Position")) else idx + 1
        driver = row.get("Abbreviation", row.get("FullName", "N/A"))[:10]
        team = row.get("TeamName", "N/A")[:16]
        status = row.get("Status", "")[:10]

        # Считаем пит-стопы
        n_stops = 0
        if session_data_loaded(session, "laps"):
            driver_num = row.get("DriverNumber")
            if driver_num is not None:
                driver_laps = session.laps[session.laps["DriverNumber"] == driver_num]
                if "Stint" in driver_laps.columns:
                    n_stops = driver_laps["Stint"].nunique() - 1

        print(f"{pos:>4} {driver:<12} {team:<18} {status:<12} {n_stops:<10}")

    print(f"{'=' * 80}")

    # Стратегия шин (топ-5)
    strategy = processor.get_pit_stop_strategy(session)
    if not strategy.empty:
        print(f"\n--- {i18n.t('tyre_strategy')} (Top 5) ---")
        top_drivers = results.head(5)["Abbreviation"].tolist() if "Abbreviation" in results.columns else []
        top_strategy = strategy[strategy["Driver"].isin(top_drivers)]

        if not top_strategy.empty:
            print(f"\n{'=' * 60}")
            print(f"{i18n.t('driver'):<12} {i18n.t('stint'):<8} {i18n.t('compound'):<12} {i18n.t('stint_len'):<15}")
            print("-" * 60)
            for _, row in top_strategy.iterrows():
                driver = row["Driver"][:10]
                stint = int(row["Stint"])
                compound = row["Compound"][:10]
                stint_len = int(row["StintLength"])
                print(f"{driver:<12} {stint:<8} {compound:<12} {stint_len:<15}")
            print(f"{'=' * 60}")


def print_practice_summary(session: Session, i18n: I18n):
    """
    Выводит сводку результатов тренировки.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    fastest_laps = processor.get_fastest_laps(session)
    if fastest_laps.empty:
        print(f"\n{i18n.t('error_no_data')}")
        return

    print(f"\n--- {i18n.t('practice_results')} ---")

    # Лучшее время
    fastest = fastest_laps.iloc[0]
    driver = fastest.get("Driver", "N/A")
    print(f"\n{i18n.t('practice_fastest', driver=driver, time=format_timedelta(fastest['LapTime']))}")

    # Таблица
    print(f"\n{'=' * 70}")
    header = (
        f"{'#':>3} {i18n.t('driver'):<12} "
        f"{i18n.t('team'):<18} {i18n.t('best_lap'):<14} "
        f"{i18n.t('total_laps'):<10} {i18n.t('gap_to_pole'):<10}"
    )
    print(header)
    print("-" * 70)

    pole_time = fastest_laps.iloc[0]["LapTime"]

    for idx, (_, row) in enumerate(fastest_laps.iterrows()):
        driver = row.get("Driver", "N/A")[:10]
        team = row.get("Team", "N/A")[:16]
        lap_time = row.get("LapTime")
        total_laps = int(row.get("LapNumber", 0)) if pd.notna(row.get("LapNumber")) else 0

        gap = ""
        if lap_time is not None and pole_time is not None and lap_time != pole_time:
            gap_sec = (lap_time - pole_time).total_seconds()
            gap = format_gap(gap_sec)

        print(f"{idx + 1:>3} {driver:<12} {team:<18} "
              f"{format_timedelta(lap_time):<14} {total_laps:<10} {gap:<10}")

    print(f"{'=' * 70}")


def print_sprint_summary(session: Session, i18n: I18n):
    """
    Выводит сводку результатов спринта.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    # Для спринта используем сводку как для гонки
    print_race_summary(session, i18n)


def print_summary(session: Session, i18n: I18n):
    """
    Выводит полную сводку в зависимости от типа сессии.

    Args:
        session: Объект Session с загруженными данными
        i18n: Объект интернационализации
    """
    print_session_summary(session, i18n)

    session_type = session.name if hasattr(session, "name") else ""

    if session_type in ("FP1", "FP2", "FP3"):
        print_practice_summary(session, i18n)
    elif session_type == "Q":
        print_qualifying_summary(session, i18n)
    elif session_type == "R":
        print_race_summary(session, i18n)
    elif session_type in ("S", "SQ"):
        print_sprint_summary(session, i18n)
    else:
        print(f"\n{i18n.t('error_no_data')}")