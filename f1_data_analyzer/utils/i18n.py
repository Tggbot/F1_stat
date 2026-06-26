"""
Модуль интернационализации (i18n).
Поддерживает русский (RU) и английский (EN) языки.
"""

TRANSLATIONS = {
    "ru": {
        # Общие
        "app_title": "F1 Data Analyzer",
        "select_language": "Выберите язык / Select language:",
        "lang_ru": "Русский",
        "lang_en": "English",
        "select_year": "Выберите год:",
        "loading_gps": "Загрузка списка Гран При...",
        "select_gp": "Выберите Гран При:",
        "select_session": "Выберите тип сессии:",
        "session_fp1": "FP1 — Первая тренировка",
        "session_fp2": "FP2 — Вторая тренировка",
        "session_fp3": "FP3 — Третья тренировка",
        "session_q": "Q — Квалификация",
        "session_r": "R — Гонка",
        "session_s": "S — Спринт",
        "session_sq": "SQ — Квалификация спринта",
        "loading_session": "Загрузка данных сессии...",
        "processing_data": "Обработка данных...",
        "building_charts": "Построение графиков...",
        "done": "Готово!",
        "analyze_again": "Хотите проанализировать ещё один Гран При?",
        "yes": "Да",
        "no": "Нет",
        "goodbye": "До свидания!",
        "error": "Ошибка",
        "error_no_data": "Нет данных для отображения",
        "error_loading": "Ошибка при загрузке данных",
        "error_invalid_year": "Некорректный год. Пожалуйста, введите год от 2018 до {max_year}",
        "error_no_gps": "Не удалось загрузить список Гран При",
        "error_no_session": "Не удалось загрузить данные сессии",
        "saving_chart": "Сохранение графика: {filename}",
        "exporting_csv": "Экспорт данных в CSV...",
        "exporting_excel": "Экспорт данных в Excel...",
        "output_dir": "Результаты сохранены в папку: {dir}",
        "press_enter": "Нажмите Enter для продолжения...",

        # Сводки
        "summary_title": "=== СВОДКА СЕССИИ ===",
        "event_info": "Информация о событии",
        "gp_name": "Гран При",
        "year": "Год",
        "session_type": "Тип сессии",
        "session_date": "Дата",
        "weather": "Погода",
        "air_temp": "Температура воздуха",
        "track_temp": "Температура трассы",
        "humidity": "Влажность",
        "wind_speed": "Скорость ветра",
        "n_drivers": "Количество пилотов",
        "n_laps": "Количество кругов",
        "n_weather": "Данные о погоде",
        "n_weather_unavailable": "недоступны",

        # Квалификация
        "qualifying_results": "РЕЗУЛЬТАТЫ КВАЛИФИКАЦИИ",
        "pos": "Поз",
        "driver": "Пилот",
        "team": "Команда",
        "q1": "Q1",
        "q2": "Q2",
        "q3": "Q3",
        "gap_to_pole": "Отставание",
        "laps_q": "Круги",
        "top_10": "Топ-10",
        "pole_position": "Поул-позиция",
        "best_time": "Лучшее время",

        # Гонка
        "race_results": "РЕЗУЛЬТАТЫ ГОНКИ",
        "position": "Поз",
        "driver_name": "Пилот",
        "team_name": "Команда",
        "status": "Статус",
        "pit_stops": "Пит-стопы",
        "fastest_lap": "Лучший круг",
        "avg_pace": "Средний темп",
        "race_fastest_lap": "Самый быстрый круг гонки",
        "race_fastest_lap_by": "Самый быстрый круг: {driver} — {time}",
        "race_winner": "Победитель гонки: {driver} — {team}",
        "stint": "Стинг",
        "compound": "Состав",
        "stint_len": "Длина стинта (круги)",
        "tyre_strategy": "Стратегия шин",

        # Тренировка
        "practice_results": "РЕЗУЛЬТАТЫ ТРЕНИРОВКИ",
        "best_lap": "Лучший круг",
        "total_laps": "Всего кругов",
        "avg_lap_time": "Среднее время круга",
        "practice_fastest": "Лучшее время тренировки: {driver} — {time}",

        # Спринт
        "sprint_results": "РЕЗУЛЬТАТЫ СПРИНТА",
        "sprint_winner": "Победитель спринта: {driver} — {team}",

        # Графики
        "chart_qualifying_results": "Результаты квалификации",
        "chart_sector_comparison": "Сравнение секторов (топ-10)",
        "chart_qualifying_progress": "Прогресс Q1 → Q2 → Q3",
        "chart_speed_trace": "Скоростной трейс лучшего круга",
        "chart_position_changes": "Изменение позиций по ходу гонки",
        "chart_pit_strategy": "Стратегия пит-стопов",
        "chart_lap_distribution": "Распределение времени кругов",
        "chart_team_pace": "Темп команд",
        "chart_gap_to_leader": "Отставание от лидера",
        "chart_teammate_comparison": "Сравнение напарников",
        "chart_fastest_lap_comparison": "Сравнение лучших кругов",
        "chart_lap_progression": "Прогресс времени кругов",
        "chart_delta_time": "Delta времени относительно поула",
        "chart_speed_comparison": "Сравнение скорости",
        "chart_gear_shifts": "Переключения передач",
        "chart_throttle_brake": "Газ и тормоз",
        "chart_drs_analysis": "Анализ DRS",

        # Подписи осей
        "axis_driver": "Пилот",
        "axis_lap_time": "Время круга",
        "axis_lap_number": "Номер круга",
        "axis_speed": "Скорость (км/ч)",
        "axis_distance": "Дистанция (км)",
        "axis_sector": "Сектор",
        "axis_position": "Позиция",
        "axis_team": "Команда",
        "axis_gap": "Отставание (сек)",
        "axis_stint": "Стинг",
        "axis_compound": "Состав шин",
        "axis_lap_count": "Круги",
        "axis_throttle": "Газ (%)",
        "axis_brake": "Тормоз (on/off)",
        "axis_gear": "Передача",
        "axis_drs": "DRS (on/off)",
        "axis_rpm": "Обороты (RPM)",
        "axis_time": "Время",

        # Фильтры
        "filter_top_n": "Показать топ-{n}",
        "filter_fastest_only": "Только быстрые круги",
        "filter_all_laps": "Все круги",

        # Единицы измерения
        "unit_seconds": "сек",
        "unit_kph": "км/ч",
        "unit_celsius": "°C",
        "unit_percent": "%",
        "unit_mps": "м/с",
        "unit_laps": "круги",
        "unit_milliseconds": "мс",

        # Ошибки загрузки
        "err_no_laps": "Нет данных о кругах для этой сессии",
        "err_no_telemetry": "Нет данных телеметрии для этой сессии",
        "err_no_weather": "Нет данных о погоде для этой сессии",
        "err_no_results": "Нет результатов для этой сессии",
        "err_no_positions": "Нет данных о позициях для этой сессии",
        "err_cache_setup": "Ошибка при настройке кэширования",
        "err_session_load": "Ошибка при загрузке сессии: {error}",
        "err_invalid_session": "Некорректный тип сессии: {session_type}",
        "err_network": "Ошибка сети. Проверьте подключение к интернету",
        "err_no_data_available": "Данные для {year} {gp} ({session}) не найдены",
    },
    "en": {
        # General
        "app_title": "F1 Data Analyzer",
        "select_language": "Select language / Выберите язык:",
        "lang_ru": "Русский",
        "lang_en": "English",
        "select_year": "Select year:",
        "loading_gps": "Loading Grand Prix list...",
        "select_gp": "Select Grand Prix:",
        "select_session": "Select session type:",
        "session_fp1": "FP1 — First Practice",
        "session_fp2": "FP2 — Second Practice",
        "session_fp3": "FP3 — Third Practice",
        "session_q": "Q — Qualifying",
        "session_r": "R — Race",
        "session_s": "S — Sprint",
        "session_sq": "SQ — Sprint Qualifying",
        "loading_session": "Loading session data...",
        "processing_data": "Processing data...",
        "building_charts": "Building charts...",
        "done": "Done!",
        "analyze_again": "Would you like to analyze another Grand Prix?",
        "yes": "Yes",
        "no": "No",
        "goodbye": "Goodbye!",
        "error": "Error",
        "error_no_data": "No data to display",
        "error_loading": "Error loading data",
        "error_invalid_year": "Invalid year. Please enter a year from 2018 to {max_year}",
        "error_no_gps": "Failed to load Grand Prix list",
        "error_no_session": "Failed to load session data",
        "saving_chart": "Saving chart: {filename}",
        "exporting_csv": "Exporting data to CSV...",
        "exporting_excel": "Exporting data to Excel...",
        "output_dir": "Results saved to folder: {dir}",
        "press_enter": "Press Enter to continue...",

        # Summary
        "summary_title": "=== SESSION SUMMARY ===",
        "event_info": "Event Information",
        "gp_name": "Grand Prix",
        "year": "Year",
        "session_type": "Session Type",
        "session_date": "Date",
        "weather": "Weather",
        "air_temp": "Air Temperature",
        "track_temp": "Track Temperature",
        "humidity": "Humidity",
        "wind_speed": "Wind Speed",
        "n_drivers": "Number of Drivers",
        "n_laps": "Number of Laps",
        "n_weather": "Weather Data",
        "n_weather_unavailable": "unavailable",

        # Qualifying
        "qualifying_results": "QUALIFYING RESULTS",
        "pos": "Pos",
        "driver": "Driver",
        "team": "Team",
        "q1": "Q1",
        "q2": "Q2",
        "q3": "Q3",
        "gap_to_pole": "Gap",
        "laps_q": "Laps",
        "top_10": "Top 10",
        "pole_position": "Pole Position",
        "best_time": "Best Time",

        # Race
        "race_results": "RACE RESULTS",
        "position": "Pos",
        "driver_name": "Driver",
        "team_name": "Team",
        "status": "Status",
        "pit_stops": "Pit Stops",
        "fastest_lap": "Fastest Lap",
        "avg_pace": "Avg Pace",
        "race_fastest_lap": "Fastest Race Lap",
        "race_fastest_lap_by": "Fastest lap: {driver} — {time}",
        "race_winner": "Race winner: {driver} — {team}",
        "stint": "Stint",
        "compound": "Compound",
        "stint_len": "Stint Length (laps)",
        "tyre_strategy": "Tyre Strategy",

        # Practice
        "practice_results": "PRACTICE RESULTS",
        "best_lap": "Best Lap",
        "total_laps": "Total Laps",
        "avg_lap_time": "Avg Lap Time",
        "practice_fastest": "Practice fastest: {driver} — {time}",

        # Sprint
        "sprint_results": "SPRINT RESULTS",
        "sprint_winner": "Sprint winner: {driver} — {team}",

        # Charts
        "chart_qualifying_results": "Qualifying Results",
        "chart_sector_comparison": "Sector Comparison (Top 10)",
        "chart_qualifying_progress": "Q1 → Q2 → Q3 Progress",
        "chart_speed_trace": "Speed Trace — Fastest Lap",
        "chart_position_changes": "Position Changes During Race",
        "chart_pit_strategy": "Pit Stop Strategy",
        "chart_lap_distribution": "Lap Time Distribution",
        "chart_team_pace": "Team Pace",
        "chart_gap_to_leader": "Gap to Leader",
        "chart_teammate_comparison": "Teammate Comparison",
        "chart_fastest_lap_comparison": "Fastest Lap Comparison",
        "chart_lap_progression": "Lap Time Progression",
        "chart_delta_time": "Delta Time vs Pole",
        "chart_speed_comparison": "Speed Comparison",
        "chart_gear_shifts": "Gear Shifts",
        "chart_throttle_brake": "Throttle & Brake",
        "chart_drs_analysis": "DRS Analysis",

        # Axis labels
        "axis_driver": "Driver",
        "axis_lap_time": "Lap Time",
        "axis_lap_number": "Lap Number",
        "axis_speed": "Speed (km/h)",
        "axis_distance": "Distance (km)",
        "axis_sector": "Sector",
        "axis_position": "Position",
        "axis_team": "Team",
        "axis_gap": "Gap (sec)",
        "axis_stint": "Stint",
        "axis_compound": "Tyre Compound",
        "axis_lap_count": "Laps",
        "axis_throttle": "Throttle (%)",
        "axis_brake": "Brake (on/off)",
        "axis_gear": "Gear",
        "axis_drs": "DRS (on/off)",
        "axis_rpm": "RPM",
        "axis_time": "Time",

        # Filters
        "filter_top_n": "Show top {n}",
        "filter_fastest_only": "Fastest laps only",
        "filter_all_laps": "All laps",

        # Units
        "unit_seconds": "s",
        "unit_kph": "km/h",
        "unit_celsius": "°C",
        "unit_percent": "%",
        "unit_mps": "m/s",
        "unit_laps": "laps",
        "unit_milliseconds": "ms",

        # Load errors
        "err_no_laps": "No lap data available for this session",
        "err_no_telemetry": "No telemetry data available for this session",
        "err_no_weather": "No weather data available for this session",
        "err_no_results": "No results available for this session",
        "err_no_positions": "No position data available for this session",
        "err_cache_setup": "Error setting up cache",
        "err_session_load": "Error loading session: {error}",
        "err_invalid_session": "Invalid session type: {session_type}",
        "err_network": "Network error. Check your internet connection",
        "err_no_data_available": "No data found for {year} {gp} ({session})",
    },
}


class I18n:
    """Интернационализация. Поддерживает RU и EN."""

    def __init__(self, lang: str = "ru"):
        self.lang = lang if lang in TRANSLATIONS else "ru"

    def t(self, key: str, **kwargs) -> str:
        """
        Возвращает перевод по ключу с подстановкой параметров.

        Args:
            key: Ключ перевода
            **kwargs: Параметры для форматирования строки

        Returns:
            Переведённая строка
        """
        if key not in TRANSLATIONS.get(self.lang, {}):
            # Fallback to English or return key itself
            if key in TRANSLATIONS.get("en", {}):
                text = TRANSLATIONS["en"][key]
            else:
                return key
        else:
            text = TRANSLATIONS[self.lang][key]

        if kwargs:
            try:
                return text.format(**kwargs)
            except KeyError:
                return text
        return text

    def set_language(self, lang: str):
        """Переключает язык."""
        if lang in TRANSLATIONS:
            self.lang = lang

    @property
    def is_ru(self) -> bool:
        """Проверяет, выбран ли русский язык."""
        return self.lang == "ru"

    @property
    def is_en(self) -> bool:
        """Проверяет, выбран ли английский язык."""
        return self.lang == "en"