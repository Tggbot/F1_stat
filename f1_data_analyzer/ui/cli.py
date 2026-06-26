"""
Консольный интерфейс пользователя (CLI).
Меню выбора языка, года, Гран При, типа сессии.
"""

import sys
import fastf1
from typing import Optional, Tuple, List

from utils.i18n import I18n


def select_language() -> I18n:
    """
    Выбор языка интерфейса.

    Returns:
        Объект I18n с выбранным языком
    """
    print("\n" + "=" * 50)
    print("  F1 Data Analyzer")
    print("=" * 50)

    print("\nВыберите язык / Select language:")
    print("  1. Русский")
    print("  2. English")

    while True:
        try:
            choice = input("\n> ").strip()
            if choice == "1":
                return I18n("ru")
            elif choice == "2":
                return I18n("en")
            else:
                print("Пожалуйста, выберите 1 или 2 / Please select 1 or 2")
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)


def select_year(i18n: I18n) -> int:
    """
    Выбор года Гран При.

    Args:
        i18n: Объект интернационализации

    Returns:
        Выбранный год
    """
    import datetime
    current_year = datetime.datetime.now().year
    max_year = current_year
    min_year = 2018

    print(f"\n--- {i18n.t('select_year')} ---")
    print(f"  ({min_year}-{max_year})")

    while True:
        try:
            year_str = input("> ").strip()
            year = int(year_str)
            if min_year <= year <= max_year:
                return year
            else:
                print(i18n.t("error_invalid_year", max_year=max_year))
        except ValueError:
            print(i18n.t("error_invalid_year", max_year=max_year))
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)


def select_grand_prix(year: int, i18n: I18n) -> Tuple[str, List[dict]]:
    """
    Выбор Гран При из списка доступных.

    Args:
        year: Год
        i18n: Объект интернационализации

    Returns:
        Кортеж (название Гран При, список событий)
    """
    print(f"\n{i18n.t('loading_gps')}")

    try:
        schedule = fastf1.get_event_schedule(year)
    except Exception as e:
        print(f"{i18n.t('error')}: {i18n.t('error_no_gps')} — {e}")
        sys.exit(1)

    if schedule.empty:
        print(f"{i18n.t('error')}: {i18n.t('error_no_gps')}")
        sys.exit(1)

    # Фильтруем только гоночные уикенды (не тесты)
    events = schedule[schedule["EventFormat"] != "testing"].to_dict("records")

    print(f"\n--- {i18n.t('select_gp')} ---")
    for i, event in enumerate(events, 1):
        event_name = event.get("EventName", "Unknown")
        location = event.get("Location", "")
        country = event.get("Country", "")
        print(f"  {i:>2}. {event_name} ({country})")

    print(f"  {len(events) + 1}. {i18n.t('no') if i18n.is_ru else 'Exit'}")

    while True:
        try:
            choice_str = input("\n> ").strip()
            choice = int(choice_str)

            if choice == len(events) + 1:
                print(f"\n{i18n.t('goodbye')}")
                sys.exit(0)
            elif 1 <= choice <= len(events):
                selected = events[choice - 1]
                gp_name = selected.get("EventName", "Unknown")
                return gp_name, events
            else:
                print(f"Пожалуйста, выберите 1-{len(events) + 1}")
        except ValueError:
            print(f"Пожалуйста, введите число от 1 до {len(events) + 1}")
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)


def select_session_type(i18n: I18n, events: List[dict], gp_name: str) -> str:
    """
    Выбор типа сессии для выбранного Гран При.

    Args:
        i18n: Объект интернационализации
        events: Список всех событий
        gp_name: Название выбранного Гран При

    Returns:
        Тип сессии ('FP1', 'FP2', 'FP3', 'Q', 'R', 'S', 'SQ')
    """
    # Находим выбранное событие
    selected_event = None
    for event in events:
        if event.get("EventName") == gp_name:
            selected_event = event
            break

    if selected_event is None:
        print(f"{i18n.t('error')}: {i18n.t('error_no_session')}")
        sys.exit(1)

    # Определяем доступные сессии
    session_types = []

    # Всегда доступны FP1, FP2, FP3, Q, R
    for st in ["FP1", "FP2", "FP3", "Q", "R"]:
        session_types.append(st)

    # Спринт и квалификация спринта — если есть
    if selected_event.get("HasSprint"):
        session_types.append("S")
        session_types.append("SQ")

    print(f"\n--- {i18n.t('select_session')} ---")
    for i, st in enumerate(session_types, 1):
        display_name = {
            "FP1": i18n.t("session_fp1"),
            "FP2": i18n.t("session_fp2"),
            "FP3": i18n.t("session_fp3"),
            "Q": i18n.t("session_q"),
            "R": i18n.t("session_r"),
            "S": i18n.t("session_s"),
            "SQ": i18n.t("session_sq"),
        }.get(st, st)
        print(f"  {i:>2}. {display_name}")

    while True:
        try:
            choice_str = input("\n> ").strip()
            choice = int(choice_str)

            if 1 <= choice <= len(session_types):
                return session_types[choice - 1]
            else:
                print(f"Пожалуйста, выберите 1-{len(session_types)}")
        except ValueError:
            print(f"Пожалуйста, введите число от 1 до {len(session_types)}")
        except (EOFError, KeyboardInterrupt):
            print()
            sys.exit(0)


def ask_continue(i18n: I18n) -> bool:
    """
    Спрашивает, хочет ли пользователь продолжить.

    Args:
        i18n: Объект интернационализации

    Returns:
        True если пользователь хочет продолжить
    """
    print(f"\n--- {i18n.t('analyze_again')} ---")
    print(f"  1. {i18n.t('yes')}")
    print(f"  2. {i18n.t('no')}")

    while True:
        try:
            choice = input("\n> ").strip()
            if choice == "1":
                return True
            elif choice == "2":
                print(f"\n{i18n.t('goodbye')}")
                return False
            else:
                print(f"Пожалуйста, выберите 1 или 2")
        except (EOFError, KeyboardInterrupt):
            print()
            return False


def wait_for_enter(i18n: I18n):
    """
    Ожидает нажатия Enter.

    Args:
        i18n: Объект интернационализации
    """
    input(f"\n{i18n.t('press_enter')}")