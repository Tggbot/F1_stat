"""
Модуль обработки и систематизации данных сессии F1.
"""

import pandas as pd
import numpy as np
from fastf1.core import Session
from typing import Optional, Dict, Any

from utils.helpers import session_data_loaded


def get_qualifying_results(session: Session) -> pd.DataFrame:
    """
    Формирует DataFrame с результатами квалификации.

    Включает: позицию, пилота, команду, времена Q1/Q2/Q3, количество кругов.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с результатами квалификации
    """
    if not session_data_loaded(session, "results") or session.results is None or session.results.empty:
        return pd.DataFrame()

    results = session.results.copy()

    # Определяем, какие колонки доступны
    cols = ["Position", "DriverNumber", "Abbreviation", "FullName", "TeamName", "Status"]
    available_cols = [c for c in cols if c in results.columns]

    # Добавляем времена Q1/Q2/Q3
    time_cols = []
    for q in ["Q1", "Q2", "Q3"]:
        if q in results.columns:
            time_cols.append(q)
            available_cols.append(q)

    if not available_cols:
        return pd.DataFrame()

    df = results[available_cols].copy()

    # Сортируем по позиции
    if "Position" in df.columns:
        df["Position"] = pd.to_numeric(df["Position"], errors="coerce")
        df = df.sort_values("Position").reset_index(drop=True)

    return df


def get_race_results(session: Session) -> pd.DataFrame:
    """
    Формирует DataFrame с финишными результатами гонки.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с результатами гонки
    """
    if not session_data_loaded(session, "results") or session.results is None or session.results.empty:
        return pd.DataFrame()

    results = session.results.copy()

    cols = [
        "Position", "DriverNumber", "Abbreviation", "FullName",
        "TeamName", "Status", "Points", "GridPosition", "Time",
    ]
    available_cols = [c for c in cols if c in results.columns]

    if not available_cols:
        return pd.DataFrame()

    df = results[available_cols].copy()

    if "Position" in df.columns:
        df["Position"] = pd.to_numeric(df["Position"], errors="coerce")
        df = df.sort_values("Position").reset_index(drop=True)

    return df


def get_fastest_laps(session: Session) -> pd.DataFrame:
    """
    Возвращает лучший круг каждого пилота.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с лучшими кругами пилотов
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    # Получаем лучший круг каждого пилота
    fastest_laps = session.laps.groupby("DriverNumber").apply(
        lambda x: x.loc[x["LapTime"].idxmin()]
    ).reset_index(drop=True)

    # Сортируем по времени
    fastest_laps = fastest_laps.sort_values("LapTime").reset_index(drop=True)

    # Выбираем нужные колонки
    cols = [
        "DriverNumber", "Driver", "Team", "LapTime", "LapNumber",
        "Compound", "TyreLife", "IsPersonalBest",
    ]
    available_cols = [c for c in cols if c in fastest_laps.columns]

    if "Driver" not in fastest_laps.columns and "DriverNumber" in fastest_laps.columns:
        available_cols.insert(1, "DriverNumber")

    result = fastest_laps[available_cols].copy() if available_cols else fastest_laps

    return result


def get_pit_stop_strategy(session: Session) -> pd.DataFrame:
    """
    Анализирует стратегию пит-стопов (составы шин, длина стинтов).

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame со стратегией пит-стопов по пилотам
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    # Фильтруем только гоночные круги (исключаем in/out laps)
    if "IsAccurate" in laps.columns:
        laps = laps[laps["IsAccurate"] == True]

    # Группируем по пилоту и стинту
    if "Stint" not in laps.columns or "Compound" not in laps.columns:
        return pd.DataFrame()

    strategy = laps.groupby(["Driver", "Stint"]).agg(
        Compound=("Compound", "first"),
        StintLength=("LapNumber", "count"),
        StartLap=("LapNumber", "min"),
        EndLap=("LapNumber", "max"),
        AvgLapTime=("LapTime", "mean"),
    ).reset_index()

    # Сортируем по пилоту и стинту
    strategy = strategy.sort_values(["Driver", "Stint"]).reset_index(drop=True)

    return strategy


def get_position_history(session: Session) -> pd.DataFrame:
    """
    Возвращает историю позиций по кругам для каждого пилота.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с историей позиций
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    if "Position" not in laps.columns or "Driver" not in laps.columns:
        return pd.DataFrame()

    # Берём позицию на каждом круге для каждого пилота
    pos_history = laps[["Driver", "DriverNumber", "LapNumber", "Position"]].copy()
    pos_history = pos_history.dropna(subset=["Position"])
    pos_history["Position"] = pos_history["Position"].astype(int)

    return pos_history.sort_values(["Driver", "LapNumber"]).reset_index(drop=True)


def get_team_pace(session: Session) -> pd.DataFrame:
    """
    Рассчитывает средний темп каждой команды.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame со средним темпом команд
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    if "Team" not in laps.columns:
        return pd.DataFrame()

    # Фильтруем только точные круги
    if "IsAccurate" in laps.columns:
        laps = laps[laps["IsAccurate"] == True]

    # Убираем выбросы (очень медленные круги)
    if "LapTime" in laps.columns:
        lap_times = laps["LapTime"].dropna()
        if not lap_times.empty:
            q99 = lap_times.quantile(0.99)
            laps = laps[laps["LapTime"] <= q99]

    # Группируем по командам
    team_pace = laps.groupby("Team").agg(
        AvgLapTime=("LapTime", "mean"),
        MedianLapTime=("LapTime", "median"),
        StdLapTime=("LapTime", "std"),
        FastestLap=("LapTime", "min"),
        LapCount=("LapTime", "count"),
    ).reset_index()

    team_pace = team_pace.sort_values("AvgLapTime").reset_index(drop=True)

    return team_pace


def get_lap_time_distribution(session: Session) -> pd.DataFrame:
    """
    Возвращает распределение времени кругов по пилотам.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с временами кругов
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    cols = ["Driver", "DriverNumber", "Team", "LapTime", "LapNumber", "Compound"]
    available_cols = [c for c in cols if c in laps.columns]

    if not available_cols:
        return pd.DataFrame()

    df = laps[available_cols].copy()
    df = df.dropna(subset=["LapTime"])

    return df


def get_gap_to_leader(session: Session) -> pd.DataFrame:
    """
    Рассчитывает отставание каждого пилота от лидера по кругам.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с отставанием от лидера
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    if "LapTime" not in laps.columns or "Driver" not in laps.columns:
        return pd.DataFrame()

    # Берём только точные круги
    if "IsAccurate" in laps.columns:
        laps = laps[laps["IsAccurate"] == True]

    # Для каждого круга находим лидера (минимальное время круга)
    lap_leader = laps.groupby("LapNumber").apply(
        lambda x: x.loc[x["LapTime"].idxmin()]
    ).reset_index(drop=True)

    leader_times = lap_leader[["LapNumber", "LapTime"]].rename(
        columns={"LapTime": "LeaderLapTime"}
    )

    # Соединяем с данными всех пилотов
    result = laps.merge(leader_times, on="LapNumber", how="left")

    # Рассчитываем отставание
    result["GapToLeader"] = result["LapTime"] - result["LeaderLapTime"]

    # Убираем лидера (у него отставание 0)
    result = result[result["GapToLeader"].notna()]

    return result[["Driver", "DriverNumber", "LapNumber", "LapTime", "GapToLeader"]]


def get_teammate_comparison(session: Session) -> pd.DataFrame:
    """
    Сравнивает напарников по командам.

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame со сравнением напарников
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    if "Team" not in laps.columns or "Driver" not in laps.columns:
        return pd.DataFrame()

    # Группируем по командам и собираем пилотов
    teams = laps.groupby("Team")["Driver"].unique().reset_index()
    teams["N_Drivers"] = teams["Driver"].apply(len)

    # Оставляем только команды с 2 пилотами
    teams = teams[teams["N_Drivers"] == 2]

    if teams.empty:
        return pd.DataFrame()

    # Для каждой команды собираем данные
    result = []
    for _, row in teams.iterrows():
        team = row["Team"]
        drivers = row["Driver"]
        team_laps = laps[laps["Team"] == team].copy()

        if "IsAccurate" in team_laps.columns:
            team_laps = team_laps[team_laps["IsAccurate"] == True]

        for driver in drivers:
            driver_laps = team_laps[team_laps["Driver"] == driver]
            if driver_laps.empty:
                continue

            best_lap = driver_laps["LapTime"].min()
            avg_lap = driver_laps["LapTime"].mean()
            total_laps = len(driver_laps)

            result.append({
                "Team": team,
                "Driver": driver,
                "BestLap": best_lap,
                "AvgLapTime": avg_lap,
                "TotalLaps": total_laps,
            })

    if not result:
        return pd.DataFrame()

    df = pd.DataFrame(result)
    return df.sort_values(["Team", "BestLap"]).reset_index(drop=True)


def get_sector_times(session: Session, top_n: int = 10) -> pd.DataFrame:
    """
    Возвращает времена по секторам для топ-N пилотов.

    Args:
        session: Объект Session с загруженными данными
        top_n: Количество пилотов для анализа

    Returns:
        DataFrame с временами по секторам
    """
    if not session_data_loaded(session, "laps") or session.laps is None or session.laps.empty:
        return pd.DataFrame()

    laps = session.laps.copy()

    # Проверяем наличие данных по секторам
    sector_cols = ["Sector1Time", "Sector2Time", "Sector3Time"]
    available_sectors = [c for c in sector_cols if c in laps.columns]

    if not available_sectors or "Driver" not in laps.columns:
        return pd.DataFrame()

    # Берём лучший круг каждого пилота
    fastest_laps = laps.loc[laps.groupby("Driver")["LapTime"].idxmin()]

    # Берём топ-N по времени круга
    fastest_laps = fastest_laps.sort_values("LapTime").head(top_n)

    cols = ["Driver", "Team", "LapTime"] + available_sectors
    result = fastest_laps[cols].copy()

    return result.reset_index(drop=True)


def get_qualifying_progress(session: Session) -> pd.DataFrame:
    """
    Возвращает прогресс пилотов по сессиям квалификации (Q1/Q2/Q3).

    Args:
        session: Объект Session с загруженными данными

    Returns:
        DataFrame с временами по сессиям квалификации
    """
    if not session_data_loaded(session, "results") or session.results is None or session.results.empty:
        return pd.DataFrame()

    results = session.results.copy()

    time_cols = []
    for q in ["Q1", "Q2", "Q3"]:
        if q in results.columns:
            time_cols.append(q)

    if not time_cols:
        return pd.DataFrame()

    cols = ["Position", "DriverNumber", "Abbreviation", "FullName", "TeamName"] + time_cols
    available_cols = [c for c in cols if c in results.columns]

    df = results[available_cols].copy()

    if "Position" in df.columns:
        df["Position"] = pd.to_numeric(df["Position"], errors="coerce")
        df = df.sort_values("Position").reset_index(drop=True)

    return df