#!/usr/bin/env python3
"""
F1 Analyzer - Программа для анализа данных Формулы 1
====================================================

Эта программа позволяет выбирать события Формулы 1 (год, Гран При, тип сессии)
и строить наглядные графики на основе полученных данных.

Поддерживаемые типы сессий:
- FP1, FP2, FP3 (тренировки)
- Q, Qualifying (квалификация)
- R, Race (гонка)
- S, Sprint (спринт)
- SQ, SS (дополнительные сессии)

Использование:
    python f1_analyzer.py

Требования:
- Python 3.9+
- FastF1 3.7.0
- Matplotlib 3.9.4
- pandas

Автор: F1 Analyzer
"""

import os
import sys
import fastf1
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
import pandas as pd
from datetime import datetime

# Настройки matplotlib для красивых графиков
plt.style.use('seaborn-v0_8-darkgrid')
plt.rcParams['figure.figsize'] = (14, 8)
plt.rcParams['font.size'] = 10

# Глобальные переменные
OUTPUT_DIR = "output"
CACHE_DIR = None


def setup_output_directory():
    """Создает папку для сохранения графиков, если она не существует."""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Создана папка '{OUTPUT_DIR}' для сохранения графиков.")


def select_year():
    """Позволяет пользователю выбрать год (от 2018 до текущего)."""
    current_year = datetime.now().year
    print(f"\n{'='*60}")
    print("Выберите год (2018 - {current_year})".format(current_year=current_year))
    print(f"{'='*60}")
    
    while True:
        try:
            year = int(input("Введите год (например, 2023): "))
            if 2018 <= year <= current_year:
                return year
            else:
                print(f"Пожалуйста, введите год в диапазоне от 2018 до {current_year}.")
        except ValueError:
            print("Ошибка: введите целое число.")


def select_event(year):
    """Позволяет пользователю выбрать Гран При через нечеткий поиск."""
    print(f"\n{'='*60}")
    print(f"Загрузка событий для года {year}...")
    print(f"{'='*60}")
    
    try:
        events = fastf1.get_events(year)
        if events.empty:
            print("Ошибка: не удалось загрузить список событий для указанного года.")
            return None
        
        print(f"\nНайдено {len(events)} событий:")
        print("-" * 60)
        for idx, row in events.iterrows():
            print(f"{idx}: {row['Country']} - {row['Location'] if pd.notna(row['Location']) else row['Name']}")
        
        print("-" * 60)
        
        while True:
            try:
                choice = input("Выберите номер события или введите название: ").strip()
                # Попытка интерпретировать как номер
                event_index = int(choice)
                if 1 <= event_index <= len(events):
                    return events.iloc[event_index - 1]
                else:
                    print(f"Пожалуйста, выберите число от 1 до {len(events)}.")
            except ValueError:
                # Нечеткий поиск по названию
                search_term = choice.lower()
                matching_events = events[
                    events['Country'].str.lower().str.contains(search_term) |
                    events['Name'].str.lower().str.contains(search_term) |
                    events['Location'].str.lower().str.contains(search_term) |
                    events['OfficialName'].str.lower().str.contains(search_term)
                ]
                
                if not matching_events.empty:
                    if len(matching_events) == 1:
                        return matching_events.iloc[0]
                    else:
                        print(f"\nНайдено {len(matching_events)} совпадений:")
                        print("-" * 60)
                        for idx, row in matching_events.iterrows():
                            print(f"{idx}: {row['Country']} - {row['Name']}")
                        print("-" * 60)
                        while True:
                            try:
                                choice = int(input("Выберите номер события: "))
                                if choice in matching_events.index:
                                    return matching_events.loc[choice]
                                else:
                                    print(f"Пожалуйста, выберите допустимый индекс из списка.")
                            except ValueError:
                                print("Введите число.")
                else:
                    print("Не найдено событий, соответствующих вашему запросу.")
                    
    except Exception as e:
        print(f"Ошибка при загрузке событий: {e}")
        print("Проверьте подключение к интернету и попробуйте позже.")
        return None


def select_session_type(event):
    """Позволяет пользователю выбрать тип сессии."""
    print(f"\n{'='*60}")
    print(f"Выбор типа сессии для {event['Name']}")
    print(f"{'='*60}")
    
    session_types = {
        'FP1': 'Practice 1',
        'FP2': 'Practice 2',
        'FP3': 'Practice 3',
        'Q': 'Qualifying',
        'R': 'Race',
        'S': 'Sprint',
        'SQ': 'Sprint Qualifying',
        'SS': 'Sprint Shootout'
    }
    
    print("\nДоступные типы сессий:")
    print("-" * 60)
    for key, value in session_types.items():
        print(f"{key}: {value}")
    print("-" * 60)
    
    while True:
        choice = input("Введите код типа сессии (например, Q для квалификации): ").strip().upper()
        if choice in session_types:
            return choice
        else:
            print("Неверный код. Пожалуйста, введите один из предложенных кодов.")


def load_session(year, event, session_type):
    """Загружает данные сессии."""
    print(f"\n{'='*60}")
    print(f"Загрузка данных для {event['Name']} - {session_type}...")
    print(f"{'='*60}")
    
    try:
        # Используем нечеткий поиск для названия Гран При
        gp_name = event['Name']
        
        # Загружаем сессию
        session = fastf1.get_session(year, gp_name, session_type)
        
        # Загружаем данные с ограничениями для совместимости с FastF1 3.7.0
        session.load(laps=False, telemetry=False, weather=False, messages=False)
        
        print(f"Данные успешно загружены!")
        return session
        
    except Exception as e:
        print(f"Ошибка при загрузке данных: {e}")
        print("Возможные причины:")
        print("- Событие еще не прошло (данные недоступны)")
        print("- Ограничения API FastF1 (некоторые данные могут быть недоступны)")
        print("- Проблемы с подключением к интернету")
        return None


def plot_qualifying_results(session, event, session_type):
    """Строит график результатов квалификации."""
    try:
        if not hasattr(session, 'results') or session.results.empty:
            print("Недостаточно данных для построения графика результатов квалификации.")
            return False
        
        # Получаем топ-20 пилотов по времени квалификации
        results = session.results.head(20)
        
        # Создаем график
        plt.figure(figsize=(14, 8))
        
        # Получаем цвета команд
        team_colors = []
        for driver in results.index:
            try:
                color = fastf1.plotting.get_driver_color(driver)
                team_colors.append(color if color else '#333333')
            except:
                team_colors.append('#333333')
        
        # Строим горизонтальный бар-чарт
        times = results['Q3'].dropna() if 'Q3' in results.columns and results['Q3'].notna().any() else \
                results['Q2'].dropna() if 'Q2' in results.columns and results['Q2'].notna().any() else \
                results['Q1']
        
        if times.empty:
            print("Недостаточно данных о времени кругов для построения графика.")
            return False
        
        drivers = [fastf1.get_driver(driver, session.year)['FullName'] for driver in results.index[:len(times)]]
        
        plt.barh(drivers, times, color=team_colors[:len(times)])
        plt.xlabel('Время (сек)')
        plt.ylabel('Пилот')
        plt.title(f'Результаты квалификации - {event["Name"]} {session.year}')
        plt.gca().invert_yaxis()  # Лидер на верху
        
        # Сохраняем график
        filename = f"{session.year}_{event['Name'].replace(' ', '_')}_{session_type}_QualifyingResults.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"График результатов квалификации сохранен: {filepath}")
        return True
        
    except Exception as e:
        print(f"Ошибка при построении графика результатов квалификации: {e}")
        return False


def plot_lap_times_comparison(session, event, session_type):
    """Строит график сравнения времени кругов."""
    try:
        # Загружаем данные о кругах с ограничениями
        session.load(laps=True, telemetry=False, weather=False, messages=False)
        
        laps = session.laps
        if laps.empty:
            print("Недостаточно данных о кругах для построения графика.")
            return False
        
        # Получаем уникальных пилотов
        drivers = laps['Driver'].unique()[:10]  # Топ-10 пилотов
        
        # Создаем график
        plt.figure(figsize=(14, 8))
        
        for driver in drivers:
            driver_laps = laps[laps['Driver'] == driver]
            
            # Получаем время кругов
            lap_times = driver_laps['LapTime'].dropna()
            
            if not lap_times.empty:
                # Конвертируем время в секунды
                lap_times_seconds = lap_times.dt.total_seconds()
                plt.plot(lap_times_seconds.index, lap_times_seconds.values, 
                        marker='o', label=fastf1.get_driver(driver, session.year)['FullName'],
                        markersize=4)
        
        plt.xlabel('Номер круга')
        plt.ylabel('Время круга (сек)')
        plt.title(f'Сравнение времени кругов - {event["Name"]} {session.year}')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        
        # Сохраняем график
        filename = f"{session.year}_{event['Name'].replace(' ', '_')}_{session_type}_LapTimes.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"График сравнения времени кругов сохранен: {filepath}")
        return True
        
    except Exception as e:
        print(f"Ошибка при построении графика сравнения времени кругов: {e}")
        return False


def plot_position_changes(session, event, session_type):
    """Строит график изменений позиций."""
    try:
        # Загружаем данные о кругах
        session.load(laps=True, telemetry=False, weather=False, messages=False)
        
        laps = session.laps
        if laps.empty:
            print("Недостаточно данных о кругах для построения графика изменений позиций.")
            return False
        
        # Получаем уникальных пилотов
        drivers = laps['Driver'].unique()[:10]  # Топ-10 пилотов
        
        # Создаем график
        plt.figure(figsize=(14, 8))
        
        for driver in drivers:
            driver_laps = laps[laps['Driver'] == driver]
            
            # Получаем позиции по кругам
            positions = driver_laps['Position'].dropna()
            
            if not positions.empty:
                plt.plot(positions.index, positions.values, 
                        marker='o', label=fastf1.get_driver(driver, session.year)['FullName'],
                        markersize=4)
        
        plt.xlabel('Номер круга')
        plt.ylabel('Позиция')
        plt.title(f'Изменения позиций - {event["Name"]} {session.year}')
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.gca().invert_yaxis()  # 1-е место на верху
        plt.grid(True, alpha=0.3)
        
        # Сохраняем график
        filename = f"{session.year}_{event['Name'].replace(' ', '_')}_{session_type}_PositionChanges.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"График изменений позиций сохранен: {filepath}")
        return True
        
    except Exception as e:
        print(f"Ошибка при построении графика изменений позиций: {e}")
        return False


def plot_team_statistics(session, event, session_type):
    """Строит график статистики команд."""
    try:
        # Загружаем данные о кругах
        session.load(laps=True, telemetry=False, weather=False, messages=False)
        
        laps = session.laps
        if laps.empty:
            print("Недостаточно данных о кругах для построения статистики команд.")
            return False
        
        # Группируем данные по командам
        team_stats = laps.groupby('Team')['LapTime'].agg(['mean', 'std', 'count'])
        team_stats = team_stats.dropna()
        
        if team_stats.empty:
            print("Недостаточно данных для построения статистики команд.")
            return False
        
        # Сортируем по среднему времени
        team_stats = team_stats.sort_values('mean')
        
        # Создаем график
        fig, ax = plt.subplots(figsize=(14, 8))
        
        # Получаем цвета команд
        team_colors = []
        for team in team_stats.index:
            try:
                color = fastf1.plotting.get_team_color(team, session.year)
                team_colors.append(color if color else '#333333')
            except:
                team_colors.append('#333333')
        
        # Строим бар-чарт среднего времени
        ax.bar(team_stats.index, team_stats['mean'], color=team_colors, yerr=team_stats['std'])
        ax.set_xlabel('Команда')
        ax.set_ylabel('Среднее время круга (сек)')
        ax.set_title(f'Статистика команд - {event["Name"]} {session.year}')
        plt.xticks(rotation=45, ha='right')
        
        # Сохраняем график
        filename = f"{session.year}_{event['Name'].replace(' ', '_')}_{session_type}_TeamStatistics.png"
        filepath = os.path.join(OUTPUT_DIR, filename)
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"График статистики команд сохранен: {filepath}")
        return True
        
    except Exception as e:
        print(f"Ошибка при построении графика статистики команд: {e}")
        return False


def main():
    """Основная функция программы."""
    print("=" * 60)
    print("F1 Analyzer - Анализ данных Формулы 1")
    print("=" * 60)
    print("\nДобро пожаловать в программу анализа данных Формулы 1!")
    print("Эта программа поможет вам выбрать событие и построить графики.")
    
    # Настройка папки для сохранения графиков
    setup_output_directory()
    
    # Настройка кэширования FastF1
    fastf1.Cache.enable_cache('~/Library/Caches/fastf1')
    
    while True:
        try:
            # Выбор года
            year = select_year()
            if year is None:
                break
            
            # Выбор Гран При
            event = select_event(year)
            if event is None:
                break
            
            # Выбор типа сессии
            session_type = select_session_type(event)
            if session_type is None:
                break
            
            # Загрузка данных сессии
            session = load_session(year, event, session_type)
            if session is None:
                break
            
            print(f"\n{'='*60}")
            print(f"Анализ данных для {event['Name']} {year} - {session_type}")
            print(f"{'='*60}")
            
            # Построение графиков
            print("\nПостроение графиков...")
            
            # График 1: Результаты квалификации
            plot_qualifying_results(session, event, session_type)
            
            # График 2: Сравнение времени кругов
            plot_lap_times_comparison(session, event, session_type)
            
            # График 3: Изменения позиций
            plot_position_changes(session, event, session_type)
            
            # График 4: Статистика команд
            plot_team_statistics(session, event, session_type)
            
            print(f"\n{'='*60}")
            print("Графики успешно построены и сохранены в папке 'output/'")
            print(f"{'='*60}")
            
            # Спрашиваем о повторном анализе
            choice = input("\nХотите проанализировать другое событие? (y/n): ").strip().lower()
            if choice != 'y':
                break
                
        except KeyboardInterrupt:
            print("\n\nПрограмма прервана пользователем.")
            break
        except Exception as e:
            print(f"\nНепредвиденная ошибка: {e}")
            print("Попробуйте начать заново.")
            continue
    
    print("\nСпасибо за использование F1 Analyzer!")
    print("До свидания!")


if __name__ == "__main__":
    main()
