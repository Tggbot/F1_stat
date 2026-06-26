"""
Графики для квалификации (Q).
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from fastf1.core import Session
from typing import Optional

from utils.i18n import I18n
from utils.helpers import format_timedelta, lap_time_to_seconds
from data import processor
from visualization.base import save_and_show, create_figure, get_team_color, format_time_axis


def plot_qualifying_results(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Bar chart отставания от поул-тайма с цветами команд.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    results = processor.get_qualifying_results(session)
    if results.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Определяем лучшее время (поул)
    time_cols = [q for q in ["Q3", "Q2", "Q1"] if q in results.columns]
    if not time_cols:
        return None

    best_time_col = time_cols[0]
    pole_time = results[best_time_col].iloc[0]

    # Берём топ-10
    top10 = results.head(10).copy()

    # Рассчитываем отставание в секундах
    gaps = []
    drivers = []
    colors = []

    for _, row in top10.iterrows():
        best_q = None
        for q in time_cols:
            if pd.notna(row.get(q)):
                best_q = row[q]
                break

        if best_q is not None and pole_time is not None:
            gap_sec = (best_q - pole_time).total_seconds()
            gaps.append(gap_sec)
        else:
            gaps.append(0)

        driver = row.get("Abbreviation", row.get("FullName", "N/A"))
        drivers.append(driver)

        team = row.get("TeamName", "")
        colors.append(get_team_color(team))

    fig, ax = create_figure(i18n.t("chart_qualifying_results"), (10, 6))

    bars = ax.barh(drivers[::-1], gaps[::-1], color=colors[::-1], edgecolor="white", linewidth=0.5)

    # Добавляем подписи времени
    for i, (bar, gap) in enumerate(zip(bars, gaps[::-1])):
        idx = len(gaps) - 1 - i
        row = top10.iloc[idx]
        best_q = None
        for q in time_cols:
            if pd.notna(row.get(q)):
                best_q = row[q]
                break
        if best_q is not None:
            time_str = format_timedelta(best_q)
            ax.text(
                bar.get_width() + 0.05,
                bar.get_y() + bar.get_height() / 2,
                time_str,
                va="center",
                fontsize=8,
            )

    ax.set_xlabel(i18n.t("axis_gap"))
    ax.set_ylabel(i18n.t("axis_driver"))
    ax.invert_yaxis()

    # Добавляем линию поула
    ax.axvline(x=0, color="gold", linewidth=2, linestyle="-", alpha=0.7)

    filename = "qualifying_results.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_sector_comparison(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Stacked bar времени по секторам для топ-10.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    sector_data = processor.get_sector_times(session, top_n=10)
    if sector_data.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    sector_cols = [c for c in ["Sector1Time", "Sector2Time", "Sector3Time"] if c in sector_data.columns]
    if len(sector_cols) < 3:
        print(f"  {i18n.t('error_no_data')}")
        return None

    # Преобразуем времена секторов в секунды
    for col in sector_cols:
        sector_data[f"{col}_sec"] = sector_data[col].apply(
            lambda x: x.total_seconds() if pd.notna(x) else 0
        )

    drivers = sector_data["Driver"].tolist()
    s1 = sector_data[f"{sector_cols[0]}_sec"].tolist()
    s2 = sector_data[f"{sector_cols[1]}_sec"].tolist()
    s3 = sector_data[f"{sector_cols[2]}_sec"].tolist()

    fig, ax = create_figure(i18n.t("chart_sector_comparison"), (12, 6))

    x = np.arange(len(drivers))
    width = 0.6

    colors = ["#e74c3c", "#3498db", "#2ecc71"]
    labels = ["Sector 1", "Sector 2", "Sector 3"]

    ax.bar(x, s1, width, label=labels[0], color=colors[0])
    ax.bar(x, s2, width, bottom=s1, label=labels[1], color=colors[1])
    ax.bar(x, s3, width, bottom=[s1[i] + s2[i] for i in range(len(s1))],
           label=labels[2], color=colors[2])

    ax.set_xlabel(i18n.t("axis_driver"))
    ax.set_ylabel(i18n.t("axis_time"))
    ax.set_xticks(x)
    ax.set_xticklabels(drivers, rotation=45, ha="right")
    ax.legend()

    filename = "sector_comparison.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_qualifying_progress(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Сравнение Q1 vs Q2 vs Q3 для каждого пилота.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график

    Returns:
        Имя файла или None
    """
    progress = processor.get_qualifying_progress(session)
    if progress.empty:
        print(f"  {i18n.t('error_no_data')}")
        return None

    time_cols = [q for q in ["Q1", "Q2", "Q3"] if q in progress.columns]
    if not time_cols:
        return None

    # Берём топ-10
    top = progress.head(10).copy()

    # Преобразуем времена в секунды
    for col in time_cols:
        top[f"{col}_sec"] = top[col].apply(
            lambda x: x.total_seconds() if pd.notna(x) else None
        )

    drivers = top["Abbreviation"].tolist() if "Abbreviation" in top.columns else top["FullName"].tolist()

    fig, ax = create_figure(i18n.t("chart_qualifying_progress"), (12, 6))

    x = np.arange(len(drivers))
    width = 0.25
    colors = ["#95a5a6", "#f39c12", "#e74c3c"]
    markers = ["o", "s", "D"]

    for i, q in enumerate(time_cols):
        times = top[f"{q}_sec"].tolist()
        valid_indices = [j for j, t in enumerate(times) if t is not None]
        valid_times = [times[j] for j in valid_indices]
        valid_x = [x[j] for j in valid_indices]

        if valid_times:
            ax.scatter(valid_x, valid_times, label=q, color=colors[i],
                      marker=markers[i], s=100, zorder=5)

            # Соединяем точки одного пилота
            if i > 0:
                prev_times = top[f"{time_cols[i-1]}_sec"].tolist()
                for j in valid_indices:
                    if prev_times[j] is not None:
                        ax.plot([x[j] - width, x[j]], [prev_times[j], times[j]],
                               color="gray", linewidth=0.5, alpha=0.5)

    ax.set_xlabel(i18n.t("axis_driver"))
    ax.set_ylabel(i18n.t("axis_time"))
    ax.set_xticks(x)
    ax.set_xticklabels(drivers, rotation=45, ha="right")
    ax.legend()
    ax.grid(True, alpha=0.3)

    filename = "qualifying_progress.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_delta_time(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Delta времени — сравнение лучшего круга каждого пилота с поулом.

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

    # Берём лучшее время (поул)
    pole_time = fastest_laps.iloc[0]["LapTime"]

    # Рассчитываем delta
    deltas = []
    drivers = []
    colors = []

    for _, row in fastest_laps.iterrows():
        lap_time = row["LapTime"]
        if lap_time is not None and pole_time is not None:
            delta_sec = (lap_time - pole_time).total_seconds()
            deltas.append(delta_sec)
        else:
            deltas.append(0)

        driver = row.get("Driver", "N/A")
        drivers.append(driver)

        team = row.get("Team", "")
        colors.append(get_team_color(team))

    fig, ax = create_figure(i18n.t("chart_delta_time"), (12, 6))

    bars = ax.barh(drivers[::-1], deltas[::-1], color=colors[::-1],
                   edgecolor="white", linewidth=0.5)

    # Добавляем подписи
    for bar, delta in zip(bars, deltas[::-1]):
        if delta > 0:
            ax.text(
                bar.get_width() + 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"+{delta:.3f}s",
                va="center",
                fontsize=8,
            )

    ax.set_xlabel(i18n.t("axis_gap"))
    ax.set_ylabel(i18n.t("axis_driver"))
    ax.invert_yaxis()

    # Линия поула
    ax.axvline(x=0, color="gold", linewidth=2, linestyle="-", alpha=0.7)

    filename = "delta_time.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename