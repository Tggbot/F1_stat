"""
Модуль экспорта данных в CSV и Excel.
"""

import os
import pandas as pd
from fastf1.core import Session
from typing import Optional

from utils.i18n import I18n
from utils.helpers import session_data_loaded
from data import processor


def export_to_csv(session: Session, output_dir: str, i18n: I18n) -> dict:
    """
    Экспортирует данные сессии в CSV-файлы.

    Создаёт файлы:
    - results.csv — результаты сессии
    - laps.csv — данные о кругах
    - telemetry.csv — телеметрия (если доступна)
    - weather.csv — погодные данные (если доступны)

    Args:
        session: Объект Session с загруженными данными
        output_dir: Директория для сохранения
        i18n: Объект интернационализации

    Returns:
        Словарь с путями к созданным файлам
    """
    os.makedirs(output_dir, exist_ok=True)
    exported_files = {}

    # Результаты
    if session_data_loaded(session, "results") and not session.results.empty:
        results_path = os.path.join(output_dir, "results.csv")
        session.results.to_csv(results_path, index=False)
        exported_files["results"] = results_path

    # Круги
    if session_data_loaded(session, "laps") and not session.laps.empty:
        laps_path = os.path.join(output_dir, "laps.csv")
        session.laps.to_csv(laps_path, index=False)
        exported_files["laps"] = laps_path

    # Телеметрия (по пилотам)
    if session_data_loaded(session, "car_data") and session.car_data is not None:
        telemetry_dir = os.path.join(output_dir, "telemetry")
        os.makedirs(telemetry_dir, exist_ok=True)
        telemetry_files = []

        for driver_num, car_data in session.car_data.items():
            if car_data is not None and not car_data.empty:
                driver_path = os.path.join(telemetry_dir, f"telemetry_{driver_num}.csv")
                car_data.to_csv(driver_path, index=False)
                telemetry_files.append(driver_path)

        if telemetry_files:
            exported_files["telemetry"] = telemetry_files

    # Погода
    if session_data_loaded(session, "weather_data") and not session.weather_data.empty:
        weather_path = os.path.join(output_dir, "weather.csv")
        session.weather_data.to_csv(weather_path, index=False)
        exported_files["weather"] = weather_path

    return exported_files


def export_to_excel(session: Session, output_dir: str, i18n: I18n) -> Optional[str]:
    """
    Экспортирует данные сессии в Excel-файл с несколькими листами.

    Листы:
    - Results — результаты сессии
    - Laps — данные о кругах
    - Telemetry — телеметрия (объединённая)
    - Weather — погодные данные

    Args:
        session: Объект Session с загруженными данными
        output_dir: Директория для сохранения
        i18n: Объект интернационализации

    Returns:
        Путь к созданному файлу или None
    """
    os.makedirs(output_dir, exist_ok=True)
    filepath = os.path.join(output_dir, "session_data.xlsx")

    try:
        with pd.ExcelWriter(filepath, engine="openpyxl") as writer:
            # Результаты
            if session_data_loaded(session, "results") and not session.results.empty:
                session.results.to_excel(writer, sheet_name="Results", index=False)

            # Круги
            if session_data_loaded(session, "laps") and not session.laps.empty:
                session.laps.to_excel(writer, sheet_name="Laps", index=False)

            # Телеметрия (объединяем всех пилотов в один лист)
            if session_data_loaded(session, "car_data") and session.car_data is not None:
                telemetry_dfs = []
                for driver_num, car_data in session.car_data.items():
                    if car_data is not None and not car_data.empty:
                        df = car_data.copy()
                        df["DriverNumber"] = driver_num
                        telemetry_dfs.append(df)

                if telemetry_dfs:
                    combined_telemetry = pd.concat(telemetry_dfs, ignore_index=True)
                    combined_telemetry.to_excel(writer, sheet_name="Telemetry", index=False)

            # Погода
            if session_data_loaded(session, "weather_data") and not session.weather_data.empty:
                session.weather_data.to_excel(writer, sheet_name="Weather", index=False)

        return filepath

    except Exception as e:
        print(f"{i18n.t('error')}: {e}")
        return None


def export_all(session: Session, output_dir: str, i18n: I18n) -> dict:
    """
    Экспортирует все данные в CSV и Excel.

    Args:
        session: Объект Session с загруженными данными
        output_dir: Директория для сохранения
        i18n: Объект интернационализации

    Returns:
        Словарь с результатами экспорта
    """
    result = {}

    print(f"\n{i18n.t('exporting_csv')}")
    csv_files = export_to_csv(session, output_dir, i18n)
    result["csv"] = csv_files
    print(f"  CSV: {len(csv_files)} файлов")

    print(f"{i18n.t('exporting_excel')}")
    excel_file = export_to_excel(session, output_dir, i18n)
    result["excel"] = excel_file
    if excel_file:
        print(f"  Excel: {excel_file}")

    return result