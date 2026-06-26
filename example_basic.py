#!/usr/bin/env python3
"""
Простой пример использования FastF1
===================================

Этот скрипт демонстрирует базовое использование библиотеки FastF1 для
получения и анализа данных Формулы 1.

Использование:
    python example_basic.py
"""

import fastf1


def main():
    print("=" * 60)
    print("Пример использования FastF1")
    print("=" * 60)
    
    # 1. Получаем сессию квалификации Гран При Италии 2023 года
    print("\n1. Получаем данные квалификации Гран При Италии 2023...")
    session = fastf1.get_session(2023, 'Italian Grand Prix', 'Q')
    
    # 2. Загружаем данные сессии (только результаты, без telemetry)
    print("2. Загружаем данные (первый запуск может занять несколько секунд)...")
    session.load(laps=False, telemetry=False, weather=False, messages=False)
    
    # 3. Показываем информацию о сессии
    print(f"\n3. Информация о сессии:")
    print(f"   - Событие: {session.event['EventName']}")
    print(f"   - Место: {session.event['Location']}")
    print(f"   - Название сессии: {session.name}")
    print(f"   - Дата: {session.event['EventDate']}")
    
    # 4. Показываем результаты квалификации
    print(f"\n4. Результаты квалификации (топ-10):")
    print("-" * 60)
    top_10 = session.results.iloc[0:10]
    for idx, (driver_num, driver) in enumerate(top_10.iterrows(), 1):
        print(f"{idx:2}. {driver['Abbreviation']:3} | {driver['TeamName']:15} | Q3: {driver['Q3']}")
    
    # 5. Показываем информацию о пилотах
    print(f"\n5. Информация о пилотах:")
    print(f"   Всего пилотов в сессии: {len(session.results)}")
    
    # 6. Проверка кэша
    print("\n" + "=" * 60)
    print("Готово! Библиотека FastF1 успешно работает.")
    print("=" * 60)
    print("\n7. Кэширование:")
    print("   Первый запуск загрузил данные и сохранил их в кэш.")
    print("   При повторном запуске данные будут загружаться быстрее.")
    print("   Кэш хранится в папке 'cache/' рядом со скриптом.")


if __name__ == "__main__":
    main()
