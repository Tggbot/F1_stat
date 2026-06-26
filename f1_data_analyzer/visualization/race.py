"""
Графики для гонки (R).
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from fastf1.core import Session
from typing import Optional

from utils.i18n import I18n
from utils.helpers import format_timedelta, lap_time_to_seconds
from data import processor
from visualization.base import save_and_show, create_figure, get_team_color


def plot_position_changes(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Изменение позиций по кругам для всех пилотов.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    pos_history = processor.get_position_history(session)
    if pos_history.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    fig, ax = create_figure(i18n.t("chart_position_changes"), (14, 8))

    # Для каждого пилота рисуем линию
    for driver in pos_history["Driver"].unique():
        driver_data = pos_history[pos_history["Driver"] == driver].sort_values("LapNumber")
        if driver_data.empty:
            continue

        # Получаем цвет команды
        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        color = get_team_color(team)

        ax.plot(
            driver_data["LapNumber"],
            driver_data["Position"],
            label=driver,
            color=color,
            linewidth=1.5,
            marker=".",
            markersize=3,
        )

    ax.set_xlabel(i18n.t("axis_lap_number"))
    ax.set_ylabel(i18n.t("axis_position"))
    ax.invert_yaxis()  # Позиция 1 сверху
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", ncol=2, fontsize=8)

    filename = "position_changes.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_pit_strategy(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Стратегия шин и пит-стопов.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    strategy = processor.get_pit_stop_strategy(session)
    if strategy.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Цвета составов шин
    compound_colors = {
        "SOFT": "#da291c",
        "MEDIUM": "#ffd700",
        "HARD": "#f2f2f2",
        "INTERMEDIATE": "#39b54a",
        "WET": "#00a1e4",
        "UNKNOWN": "#888888",
    }

    # Берём топ-10 пилотов по финишному порядку
    results = processor.get_race_results(session)
    if results.empty:
        return None

    top_drivers = results.head(10)["Abbreviation"].tolist() if "Abbreviation" in results.columns else []
    top_strategy = strategy[strategy["Driver"].isin(top_drivers)]

    if top_strategy.empty:
        return None

    fig, ax = create_figure(i18n.t("chart_pit_strategy"), (14, 8))

    y_pos = 0
    y_labels = []
    y_ticks = []

    for driver in top_drivers:
        driver_strategy = top_strategy[top_strategy["Driver"] == driver].sort_values("Stint")

        if driver_strategy.empty:
            y_pos += 1
            continue

        for _, stint in driver_strategy.iterrows():
            start = stint["StartLap"]
            end = stint["EndLap"]
            compound = stint["Compound"]
            color = compound_colors.get(compound, "#888888")

            ax.barh(
                y_pos,
                end - start + 1,
                left=start,
                height=0.6,
                color=color,
                edgecolor="black",
                linewidth=0.5,
                label=compound if y_pos == 0 else "",
            )

        y_labels.append(driver)
        y_ticks.append(y_pos)
        y_pos += 1

    ax.set_xlabel(i18n.t("axis_lap_number"))
    ax.set_ylabel(i18n.t("axis_driver"))
    ax.set_yticks(y_ticks)
    ax.set_yticklabels(y_labels)
    ax.grid(True, alpha=0.3, axis="x")

    # Легенда для составов
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=compound_colors.get(c, "#888"), label=c)
        for c in ["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"]
    ]
    ax.legend(handles=legend_elements, loc="upper right")

    filename = "pit_strategy.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_lap_time_distribution(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Violin plot распределения времени кругов по финишному порядку.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    lap_data = processor.get_lap_time_distribution(session)
    if lap_data.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Фильтруем точные круги
    if "IsAccurate" in session.laps.columns:
        accurate_laps = session.laps[session.laps["IsAccurate"] == True]
        lap_data = lap_data[lap_data.index.isin(accurate_laps.index)]

    # Берём топ-10 по финишу
    results = processor.get_race_results(session)
    if results.empty:
        return None

    top_drivers = results.head(10)["Abbreviation"].tolist() if "Abbreviation" in results.columns else []
    lap_data = lap_data[lap_data["Driver"].isin(top_drivers)]

    if lap_data.empty:
        return None

    # Преобразуем LapTime в секунды
    lap_data["LapTime_sec"] = lap_data["LapTime"].apply(lap_time_to_seconds)
    lap_data = lap_data.dropna(subset=["LapTime_sec"])

    # Убираем выбросы
    for driver in lap_data["Driver"].unique():
        driver_data = lap_data[lap_data["Driver"] == driver]["LapTime_sec"]
        if not driver_data.empty:
            q99 = driver_data.quantile(0.99)
            lap_data = lap_data[~((lap_data["Driver"] == driver) & (lap_data["LapTime_sec"] > q99))]

    fig, ax = create_figure(i18n.t("chart_lap_distribution"), (14, 7))

    # Сортируем пилотов по финишному порядку
    driver_order = [d for d in top_drivers if d in lap_data["Driver"].values]

    # Получаем цвета команд
    colors = []
    for driver in driver_order:
        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        colors.append(get_team_color(team))

    # Создаём violin plot
    positions = list(range(len(driver_order)))
    parts = ax.violinplot(
        [lap_data[lap_data["Driver"] == d]["LapTime_sec"].values for d in driver_order],
        positions=positions,
        showmeans=True,
        showmedians=True,
    )

    # Раскрашиваем violin'ы
    for i, pc in enumerate(parts["bodies"]):
        if i < len(colors):
            pc.set_facecolor(colors[i])
            pc.set_alpha(0.6)

    ax.set_xlabel(i18n.t("axis_driver"))
    ax.set_ylabel(i18n.t("axis_lap_time"))
    ax.set_xticks(positions)
    ax.set_xticklabels(driver_order, rotation=45, ha="right")
    ax.grid(True, alpha=0.3, axis="y")

    filename = "lap_time_distribution.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_team_pace(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Box plot темпа команд.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    team_pace = processor.get_team_pace(session)
    if team_pace.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Получаем данные кругов по командам
    lap_data = processor.get_lap_time_distribution(session)
    if lap_data.empty:
        return None

    if "IsAccurate" in session.laps.columns:
        accurate_laps = session.laps[session.laps["IsAccurate"] == True]
        lap_data = lap_data[lap_data.index.isin(accurate_laps.index)]

    lap_data["LapTime_sec"] = lap_data["LapTime"].apply(lap_time_to_seconds)
    lap_data = lap_data.dropna(subset=["LapTime_sec"])

    # Убираем выбросы
    for team in lap_data["Team"].unique():
        team_data = lap_data[lap_data["Team"] == team]["LapTime_sec"]
        if not team_data.empty:
            q99 = team_data.quantile(0.99)
            lap_data = lap_data[~((lap_data["Team"] == team) & (lap_data["LapTime_sec"] > q99))]

    fig, ax = create_figure(i18n.t("chart_team_pace"), (14, 7))

    # Сортируем команды по среднему времени
    team_order = team_pace.sort_values("AvgLapTime")["Team"].tolist()
    team_order = [t for t in team_order if t in lap_data["Team"].values]

    positions = list(range(len(team_order)))
    colors = [get_team_color(t) for t in team_order]

    # Box plot
    bp = ax.boxplot(
        [lap_data[lap_data["Team"] == t]["LapTime_sec"].values for t in team_order],
        positions=positions,
        patch_artist=True,
        showmeans=True,
    )

    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)

    ax.set_xlabel(i18n.t("axis_team"))
    ax.set_ylabel(i18n.t("axis_lap_time"))
    ax.set_xticks(positions)
    ax.set_xticklabels(team_order, rotation=45, ha="right")
    ax.grid(True, alpha=0.3, axis="y")

    filename = "team_pace.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_gap_to_leader(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Отставание от лидера по кругам.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    gap_data = processor.get_gap_to_leader(session)
    if gap_data.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Берём топ-10
    results = processor.get_race_results(session)
    if results.empty:
        return None

    top_drivers = results.head(10)["Abbreviation"].tolist() if "Abbreviation" in results.columns else []
    gap_data = gap_data[gap_data["Driver"].isin(top_drivers)]

    if gap_data.empty:
        return None

    # Преобразуем отставание в секунды
    gap_data["GapSec"] = gap_data["GapToLeader"].apply(
        lambda x: x.total_seconds() if pd.notna(x) else None
    )
    gap_data = gap_data.dropna(subset=["GapSec"])

    fig, ax = create_figure(i18n.t("chart_gap_to_leader"), (14, 8))

    for driver in top_drivers:
        driver_data = gap_data[gap_data["Driver"] == driver].sort_values("LapNumber")
        if driver_data.empty:
            continue

        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        color = get_team_color(team)

        ax.plot(
            driver_data["LapNumber"],
            driver_data["GapSec"],
            label=driver,
            color=color,
            linewidth=1.5,
        )

    ax.set_xlabel(i18n.t("axis_lap_number"))
    ax.set_ylabel(i18n.t("axis_gap"))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper left", ncol=2, fontsize=8)

    filename = "gap_to_leader.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_teammate_comparison(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Сравнение напарников по командам.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    comparison = processor.get_teammate_comparison(session)
    if comparison.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    fig, ax = create_figure(i18n.t("chart_teammate_comparison"), (14, 8))

    teams = comparison["Team"].unique()
    y_pos = 0

    for team in teams:
        team_data = comparison[comparison["Team"] == team]
        if len(team_data) < 2:
            continue

        color = get_team_color(team)

        for _, row in team_data.iterrows():
            best_lap_sec = row["BestLap"].total_seconds() if pd.notna(row["BestLap"]) else 0
            ax.scatter(
                best_lap_sec,
                y_pos,
                label=row["Driver"] if y_pos == 0 else "",
                color=color,
                s=100,
                zorder=5,
            )
            ax.text(
                best_lap_sec + 0.1,
                y_pos,
                row["Driver"],
                fontsize=9,
                va="center",
            )
            y_pos += 1

        # Добавляем разделитель команд
        y_pos += 0.5

    ax.set_xlabel(i18n.t("axis_lap_time"))
    ax.set_ylabel(i18n.t("axis_driver"))
    ax.grid(True, alpha=0.3, axis="x")
    ax.set_yticks([])

    filename = "teammate_comparison.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename