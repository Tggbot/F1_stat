"""
Базовые настройки и утилиты для построения графиков.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import fastf1.plotting
from typing import Optional, Tuple
from utils.i18n import I18n


# Цвета команд F1 (на случай, если fastf1.plotting не предоставляет)
TEAM_COLORS = {
    "Red Bull Racing": "#1e41ff",
    "Mercedes": "#00d2be",
    "Ferrari": "#dc0000",
    "McLaren": "#ff8700",
    "Aston Martin": "#006f62",
    "Alpine": "#0090ff",
    "Williams": "#005aff",
    "RB": "#6692ff",
    "Haas F1 Team": "#b6babd",
    "Kick Sauber": "#52e252",
    "Red Bull": "#1e41ff",
    "Mercedes-AMG Petronas": "#00d2be",
    "Scuderia Ferrari": "#dc0000",
    "McLaren F1 Team": "#ff8700",
    "Aston Martin Aramco": "#006f62",
    "Alpine F1 Team": "#0090ff",
    "Williams Racing": "#005aff",
    "Visa Cash App RB": "#6692ff",
    "MoneyGram Haas F1 Team": "#b6babd",
    "Stake F1 Team Kick Sauber": "#52e252",
}


def setup_plotting(i18n: I18n):
    """
    Настраивает глобальные параметры отображения графиков.

    Args:
        i18n: Объект интернационализации
    """
    # Используем встроенную тему FastF1
    fastf1.plotting.setup_mpl(
        mpl_timedelta=True,
        color_scheme="fastf1",
    )

    # Дополнительные настройки
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 150,
        "savefig.bbox": "tight",
        "font.size": 10,
        "axes.titlesize": 14,
        "axes.labelsize": 11,
        "legend.fontsize": 9,
        "figure.figsize": (12, 7),
    })


def get_team_color(team_name: str) -> str:
    """
    Возвращает цвет команды.

    Args:
        team_name: Название команды

    Returns:
        HEX-цвет команды
    """
    # Пробуем получить цвет через FastF1
    try:
        color = fastf1.plotting.get_team_color(team_name)
        if color:
            return color
    except Exception:
        pass

    # Fallback на локальный словарь
    return TEAM_COLORS.get(team_name, "#666666")


def save_and_show(fig: plt.Figure, filename: str, output_dir: str, i18n: I18n, show: bool = True):
    """
    Сохраняет график в файл и опционально отображает его.

    Args:
        fig: Объект Figure matplotlib
        filename: Имя файла (без пути)
        output_dir: Директория для сохранения
        i18n: Объект интернационализации
        show: Показывать ли график на экране
    """
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, filename)

    fig.savefig(filepath)
    print(f"  {i18n.t('saving_chart', filename=filename)}")

    if show:
        plt.show()
    else:
        plt.close(fig)


def format_time_axis(ax, axis: str = "y"):
    """
    Форматирует ось времени для отображения в формате mm:ss.sss.

    Args:
        ax: Объект Axes matplotlib
        axis: Какая ось ('x' или 'y')
    """
    if axis == "y":
        ax.yaxis.set_major_formatter(
            ticker.FuncFormatter(lambda x, p: f"{int(x // 60)}:{x % 60:05.2f}")
        )
    else:
        ax.xaxis.set_major_formatter(
            ticker.FuncFormatter(lambda x, p: f"{int(x // 60)}:{x % 60:05.2f}")
        )


def create_figure(title: str, figsize: Tuple[int, int] = (12, 7)) -> Tuple[plt.Figure, plt.Axes]:
    """
    Создаёт фигуру с заголовком.

    Args:
        title: Заголовок графика
        figsize: Размер фигуры (ширина, высота)

    Returns:
        Кортеж (Figure, Axes)
    """
    fig, ax = plt.subplots(figsize=figsize)
    fig.suptitle(title, fontsize=14, fontweight="bold")
    return fig, ax