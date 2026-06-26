"""
Графики для тренировок (FP1, FP2, FP3).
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


def plot_lap_time_distribution(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Violin + swarm plot времени кругов по пилотам.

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

    # Преобразуем LapTime в секунды
    lap_data["LapTime_sec"] = lap_data["LapTime"].apply(lap_time_to_seconds)
    lap_data = lap_data.dropna(subset=["LapTime_sec"])

    # Убираем выбросы
    for driver in lap_data["Driver"].unique():
        driver_data = lap_data[lap_data["Driver"] == driver]["LapTime_sec"]
        if not driver_data.empty:
            q99 = driver_data.quantile(0.99)
            q01 = driver_data.quantile(0.01)
            lap_data = lap_data[~((lap_data["Driver"] == driver) &
                                  ((lap_data["LapTime_sec"] > q99) |
                                   (lap_data["LapTime_sec"] < q01)))]

    # Сортируем пилотов по лучшему времени
    driver_order = (
        lap_data.groupby("Driver")["LapTime_sec"]
        .min()
        .sort_values()
        .index.tolist()
    )

    fig, ax = create_figure(i18n.t("chart_lap_distribution"), (14, 7))

    positions = list(range(len(driver_order)))
    colors = []

    for driver in driver_order:
        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        colors.append(get_team_color(team))

    # Violin plot
    parts = ax.violinplot(
        [lap_data[lap_data["Driver"] == d]["LapTime_sec"].values for d in driver_order],
        positions=positions,
        showmeans=True,
        showmedians=True,
    )

    for i, pc in enumerate(parts["bodies"]):
        if i < len(colors):
            pc.set_facecolor(colors[i])
            pc.set_alpha(0.5)

    # Swarm plot (точки)
    for i, driver in enumerate(driver_order):
        driver_data = lap_data[lap_data["Driver"] == driver]["LapTime_sec"].values
        # Добавляем небольшой шум для x-координаты
        x_jitter = np.random.normal(i, 0.05, size=len(driver_data))
        ax.scatter(
            x_jitter,
            driver_data,
            alpha=0.4,
            s=8,
            color=colors[i],
            zorder=3,
        )

    ax.set_xlabel(i18n.t("axis_driver"))
    ax.set_ylabel(i18n.t("axis_lap_time"))
    ax.set_xticks(positions)
    ax.set_xticklabels(driver_order, rotation=45, ha="right")
    ax.grid(True, alpha=0.3, axis="y")

    filename = "practice_lap_distribution.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_fastest_lap_comparison(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Сравнение лучших кругов пилотов.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    fastest_laps = processor.get_fastest_laps(session)
    if fastest_laps.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Берём лучшее время
    best_time = fastest_laps.iloc[0]["LapTime"]

    # Рассчитываем отставание
    drivers = []
    gaps = []
    colors = []
    time_labels = []

    for _, row in fastest_laps.iterrows():
        lap_time = row["LapTime"]
        if lap_time is not None and best_time is not None:
            gap_sec = (lap_time - best_time).total_seconds()
            gaps.append(gap_sec)
        else:
            gaps.append(0)

        driver = row.get("Driver", "N/A")
        drivers.append(driver)

        team = row.get("Team", "")
        colors.append(get_team_color(team))

        time_labels.append(format_timedelta(lap_time))

    fig, ax = create_figure(i18n.t("chart_fastest_lap_comparison"), (12, 8))

    bars = ax.barh(drivers[::-1], gaps[::-1], color=colors[::-1],
                   edgecolor="white", linewidth=0.5)

    # Подписи времени
    for bar, label in zip(bars, time_labels[::-1]):
        ax.text(
            bar.get_width() + 0.05,
            bar.get_y() + bar.get_height() / 2,
            label,
            va="center",
            fontsize=8,
        )

    ax.set_xlabel(i18n.t("axis_gap"))
    ax.set_ylabel(i18n.t("axis_driver"))
    ax.invert_yaxis()
    ax.axvline(x=0, color="gold", linewidth=2, linestyle="-", alpha=0.7)

    filename = "fastest_lap_comparison.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_team_pace(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Темп команд (box plot).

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
            q01 = team_data.quantile(0.01)
            lap_data = lap_data[~((lap_data["Team"] == team) &
                                  ((lap_data["LapTime_sec"] > q99) |
                                   (lap_data["LapTime_sec"] < q01)))]

    # Сортируем команды по среднему времени
    team_order = (
        lap_data.groupby("Team")["LapTime_sec"]
        .mean()
        .sort_values()
        .index.tolist()
    )

    fig, ax = create_figure(i18n.t("chart_team_pace"), (14, 7))

    positions = list(range(len(team_order)))
    colors = [get_team_color(t) for t in team_order]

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

    filename = "practice_team_pace.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_lap_progression(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Прогресс времени кругов по номеру круга для каждого пилота.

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

    lap_data["LapTime_sec"] = lap_data["LapTime"].apply(lap_time_to_seconds)
    lap_data = lap_data.dropna(subset=["LapTime_sec"])

    # Убираем выбросы
    q99 = lap_data["LapTime_sec"].quantile(0.99)
    q01 = lap_data["LapTime_sec"].quantile(0.01)
    lap_data = lap_data[(lap_data["LapTime_sec"] <= q99) &
                        (lap_data["LapTime_sec"] >= q01)]

    fig, ax = create_figure(i18n.t("chart_lap_progression"), (14, 8))

    # Сортируем пилотов по лучшему времени
    driver_order = (
        lap_data.groupby("Driver")["LapTime_sec"]
        .min()
        .sort_values()
        .index.tolist()
    )

    for driver in driver_order:
        driver_data = lap_data[lap_data["Driver"] == driver].sort_values("LapNumber")
        if driver_data.empty:
            continue

        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        color = get_team_color(team)

        ax.scatter(
            driver_data["LapNumber"],
            driver_data["LapTime_sec"],
            label=driver,
            color=color,
            s=15,
            alpha=0.6,
        )

    ax.set_xlabel(i18n.t("axis_lap_number"))
    ax.set_ylabel(i18n.t("axis_lap_time"))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="upper right", ncol=2, fontsize=8)

    filename = "lap_progression.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename