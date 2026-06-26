"""
Графики телеметрии: скорость, DRS, газ, тормоз, передачи.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from fastf1.core import Session
from typing import Optional, List

from utils.i18n import I18n
from utils.helpers import format_timedelta
from data import processor
from visualization.base import save_and_show, create_figure, get_team_color


def get_fastest_lap_telemetry(session: Session, driver: str):
    """
    Получает телеметрию лучшего круга указанного пилота.

    Args:
        session: Объект Session
        driver: Имя или номер пилота

    Returns:
        DataFrame с телеметрией или None
    """
    if session.laps is None or session.laps.empty:
        return None

    # Находим лучший круг пилота
    driver_laps = session.laps[session.laps["Driver"] == driver]
    if driver_laps.empty:
        return None

    fastest_lap = driver_laps.loc[driver_laps["LapTime"].idxmin()]

    # Получаем телеметрию
    try:
        telemetry = fastest_lap.get_car_data().add_distance()
        return telemetry
    except Exception:
        return None


def plot_speed_trace(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
    drivers: Optional[List[str]] = None,
) -> Optional[str]:
    """
    Speed trace — сравнение скорости лучших кругов выбранных пилотов.

    Args:
        session: Объект Session
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график
        drivers: Список пилотов для сравнения (если None — топ-3)

    Returns:
        Имя файла или None
    """
    if drivers is None:
        # Берём топ-3 по лучшему времени
        fastest_laps = processor.get_fastest_laps(session)
        if fastest_laps.empty:
            print(f"  {i18n.t('error_no_data')}")
            return None
        drivers = fastest_laps.head(3)["Driver"].tolist()

    fig, ax = create_figure(i18n.t("chart_speed_trace"), (14, 7))

    for driver in drivers:
        telemetry = get_fastest_lap_telemetry(session, driver)
        if telemetry is None or telemetry.empty:
            continue

        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        color = get_team_color(team)

        ax.plot(
            telemetry["Distance"],
            telemetry["Speed"],
            label=driver,
            color=color,
            linewidth=2,
        )

    ax.set_xlabel(i18n.t("axis_distance"))
    ax.set_ylabel(i18n.t("axis_speed"))
    ax.grid(True, alpha=0.3)
    ax.legend()

    filename = "speed_trace.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_speed_comparison(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Сравнение скорости — наложение телеметрии нескольких пилотов с delta-графиком.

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

    # Берём топ-2 для сравнения
    top2 = fastest_laps.head(2)["Driver"].tolist()
    if len(top2) < 2:
        return None

    telemetry_1 = get_fastest_lap_telemetry(session, top2[0])
    telemetry_2 = get_fastest_lap_telemetry(session, top2[1])

    if telemetry_1 is None or telemetry_2 is None:
        return None

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
    fig.suptitle(i18n.t("chart_speed_comparison"), fontsize=14, fontweight="bold")

    # Верхний график: скорость
    for driver, telemetry in [(top2[0], telemetry_1), (top2[1], telemetry_2)]:
        driver_laps = session.laps[session.laps["Driver"] == driver]
        team = driver_laps["Team"].iloc[0] if not driver_laps.empty and "Team" in driver_laps.columns else ""
        color = get_team_color(team)

        ax1.plot(
            telemetry["Distance"],
            telemetry["Speed"],
            label=driver,
            color=color,
            linewidth=2,
        )

    ax1.set_ylabel(i18n.t("axis_speed"))
    ax1.grid(True, alpha=0.3)
    ax1.legend()

    # Нижний график: delta скорости
    # Интерполируем на общую сетку расстояний
    common_distance = np.linspace(
        max(telemetry_1["Distance"].min(), telemetry_2["Distance"].min()),
        min(telemetry_1["Distance"].max(), telemetry_2["Distance"].max()),
        1000,
    )

    speed_1_interp = np.interp(
        common_distance,
        telemetry_1["Distance"],
        telemetry_1["Speed"],
    )
    speed_2_interp = np.interp(
        common_distance,
        telemetry_2["Distance"],
        telemetry_2["Speed"],
    )

    delta = speed_1_interp - speed_2_interp

    ax2.fill_between(common_distance, delta, 0,
                     where=delta > 0, color="green", alpha=0.3,
                     label=f"{top2[0]} быстрее")
    ax2.fill_between(common_distance, delta, 0,
                     where=delta < 0, color="red", alpha=0.3,
                     label=f"{top2[1]} быстрее")
    ax2.plot(common_distance, delta, color="black", linewidth=1)

    ax2.set_xlabel(i18n.t("axis_distance"))
    ax2.set_ylabel(f"{i18n.t('axis_speed')} Delta")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    filename = "speed_comparison.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_gear_shifts(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Переключения передач на лучшем круге топ-пилота.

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

    # Берём лучшего пилота
    top_driver = fastest_laps.iloc[0]["Driver"]
    telemetry = get_fastest_lap_telemetry(session, top_driver)

    if telemetry is None or "nGear" not in telemetry.columns:
        print(f"  {i18n.t('error_no_data')}")
        return None

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    fig.suptitle(
        f"{i18n.t('chart_gear_shifts')} — {top_driver}",
        fontsize=14,
        fontweight="bold",
    )

    # Верхний график: скорость
    ax1.plot(telemetry["Distance"], telemetry["Speed"], color="blue", linewidth=2)
    ax1.set_ylabel(i18n.t("axis_speed"))
    ax1.grid(True, alpha=0.3)

    # Нижний график: передачи
    ax2.step(
        telemetry["Distance"],
        telemetry["nGear"],
        where="post",
        color="red",
        linewidth=1.5,
    )
    ax2.set_xlabel(i18n.t("axis_distance"))
    ax2.set_ylabel(i18n.t("axis_gear"))
    ax2.set_ylim(0, 9)
    ax2.set_yticks(range(1, 9))
    ax2.grid(True, alpha=0.3)

    filename = "gear_shifts.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_throttle_brake(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Газ и тормоз на лучшем круге топ-пилота.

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

    top_driver = fastest_laps.iloc[0]["Driver"]
    telemetry = get_fastest_lap_telemetry(session, top_driver)

    if telemetry is None:
        print(f"  {i18n.t('error_no_data')}")
        return None

    has_throttle = "Throttle" in telemetry.columns
    has_brake = "Brake" in telemetry.columns

    if not has_throttle and not has_brake:
        print(f"  {i18n.t('error_no_data')}")
        return None

    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 10), sharex=True)
    fig.suptitle(
        f"{i18n.t('chart_throttle_brake')} — {top_driver}",
        fontsize=14,
        fontweight="bold",
    )

    # Скорость
    ax1.plot(telemetry["Distance"], telemetry["Speed"], color="blue", linewidth=2)
    ax1.set_ylabel(i18n.t("axis_speed"))
    ax1.grid(True, alpha=0.3)

    # Газ
    if has_throttle:
        ax2.plot(
            telemetry["Distance"],
            telemetry["Throttle"],
            color="green",
            linewidth=1.5,
        )
        ax2.fill_between(
            telemetry["Distance"],
            telemetry["Throttle"],
            0,
            color="green",
            alpha=0.3,
        )
    ax2.set_ylabel(i18n.t("axis_throttle"))
    ax2.set_ylim(0, 105)
    ax2.grid(True, alpha=0.3)

    # Тормоз
    if has_brake:
        ax3.fill_between(
            telemetry["Distance"],
            telemetry["Brake"] * 100,
            0,
            color="red",
            alpha=0.5,
            step="post",
        )
        ax3.step(
            telemetry["Distance"],
            telemetry["Brake"] * 100,
            where="post",
            color="red",
            linewidth=1,
        )
    ax3.set_xlabel(i18n.t("axis_distance"))
    ax3.set_ylabel(i18n.t("axis_brake"))
    ax3.set_ylim(0, 105)
    ax3.grid(True, alpha=0.3)

    filename = "throttle_brake.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename


def plot_drs_analysis(
    session: Session,
    output_dir: str,
    i18n: I18n,
    show: bool = True,
) -> Optional[str]:
    """
    Анализ DRS на лучшем круге топ-пилота.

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

    top_driver = fastest_laps.iloc[0]["Driver"]
    telemetry = get_fastest_lap_telemetry(session, top_driver)

    if telemetry is None or "DRS" not in telemetry.columns:
        print(f"  {i18n.t('error_no_data')}")
        return None

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8), sharex=True)
    fig.suptitle(
        f"{i18n.t('chart_drs_analysis')} — {top_driver}",
        fontsize=14,
        fontweight="bold",
    )

    # Скорость
    ax1.plot(telemetry["Distance"], telemetry["Speed"], color="blue", linewidth=2)
    ax1.set_ylabel(i18n.t("axis_speed"))
    ax1.grid(True, alpha=0.3)

    # DRS
    drs_on = telemetry["DRS"] > 0
    ax2.fill_between(
        telemetry["Distance"],
        drs_on.astype(float),
        0,
        where=drs_on,
        color="orange",
        alpha=0.5,
        step="post",
        label="DRS Open",
    )
    ax2.set_xlabel(i18n.t("axis_distance"))
    ax2.set_ylabel(i18n.t("axis_drs"))
    ax2.set_ylim(0, 1.5)
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["Closed", "Open"])
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    filename = "drs_analysis.png"
    save_and_show(fig, filename, output_dir, i18n, show)
    return filename