"""
Time and Session Utility functions (NY America/New_York and Portugal Europe/Lisbon DST-aware)
"""

from datetime import datetime, time as dt_time
from typing import Dict, Any
import pytz
from config import (
    NY_TIMEZONE, LISBON_TIMEZONE, PREP_TIME_HOUR, PREP_TIME_MINUTE,
    EXEC_WINDOW_START_HOUR, EXEC_WINDOW_START_MINUTE,
    EXEC_WINDOW_END_HOUR, EXEC_WINDOW_END_MINUTE,
    HARD_CLOSE_HOUR, HARD_CLOSE_MINUTE,
    AM_SILVER_BULLET_START_HOUR, AM_SILVER_BULLET_END_HOUR,
    PM_SILVER_BULLET_START_HOUR, PM_SILVER_BULLET_END_HOUR
)

def get_ny_timezone() -> pytz.timezone:
    return pytz.timezone(NY_TIMEZONE)

def get_ny_time() -> datetime:
    """Returns current datetime in America/New_York timezone."""
    tz = get_ny_timezone()
    return datetime.now(tz)

def get_lisbon_timezone() -> pytz.timezone:
    return pytz.timezone(LISBON_TIMEZONE)

def get_lisbon_time() -> datetime:
    """Returns current datetime in Europe/Lisbon timezone."""
    tz = get_lisbon_timezone()
    return datetime.now(tz)

def is_silver_bullet_window(dt: datetime = None) -> Dict[str, Any]:
    """
    Checks if given time (or current time) is within the Portugal (Europe/Lisbon) Silver Bullet execution windows:
    - AM Silver Bullet: 15:00 - 16:00 WEST
    - PM Silver Bullet: 19:00 - 20:00 WEST
    Outside these windows, order opening is TOTALLY BLOCKED (Standby / Dead Zone).
    """
    if dt is None:
        lisbon_dt = get_lisbon_time()
    else:
        tz = get_lisbon_timezone()
        if dt.tzinfo is None:
            lisbon_dt = tz.localize(dt)
        else:
            lisbon_dt = dt.astimezone(tz)

    lisbon_str = lisbon_dt.strftime("%Y-%m-%d %H:%M:%S WEST")
    current_time = lisbon_dt.time()

    # Weekend check
    if lisbon_dt.weekday() >= 5:
        return {
            "is_valid": False,
            "window_name": "Fim de Semana (Mercado Fechado)",
            "session_type": "CLOSED",
            "lisbon_dt": lisbon_dt,
            "lisbon_time_str": lisbon_str
        }

    am_start = dt_time(AM_SILVER_BULLET_START_HOUR, 0, 0)
    am_end = dt_time(AM_SILVER_BULLET_END_HOUR, 0, 0)
    pm_start = dt_time(PM_SILVER_BULLET_START_HOUR, 0, 0)
    pm_end = dt_time(PM_SILVER_BULLET_END_HOUR, 0, 0)

    is_am_window = (am_start <= current_time < am_end)
    is_pm_window = (pm_start <= current_time < pm_end)

    if is_am_window:
        return {
            "is_valid": True,
            "window_name": "AM Silver Bullet (15:00 - 16:00 WEST)",
            "session_type": "AM_SILVER_BULLET",
            "lisbon_dt": lisbon_dt,
            "lisbon_time_str": lisbon_str
        }
    elif is_pm_window:
        return {
            "is_valid": True,
            "window_name": "PM Silver Bullet (19:00 - 20:00 WEST)",
            "session_type": "PM_SILVER_BULLET",
            "lisbon_dt": lisbon_dt,
            "lisbon_time_str": lisbon_str
        }
    else:
        return {
            "is_valid": False,
            "window_name": "Zona Morta / Standby",
            "session_type": "DEAD_ZONE",
            "lisbon_dt": lisbon_dt,
            "lisbon_time_str": lisbon_str
        }

def is_within_execution_window(dt: datetime = None) -> bool:
    """
    Checks if given time (or current time) is within the NY Execution Window:
    Monday to Friday, 08:30 EST to 11:30 EST.
    """
    if dt is None:
        dt = get_ny_time()
    else:
        tz = get_ny_timezone()
        if dt.tzinfo is None:
            dt = tz.localize(dt)
        else:
            dt = dt.astimezone(tz)

    # Weekend check
    if dt.weekday() >= 5:
        return False

    start_time = dt.replace(hour=EXEC_WINDOW_START_HOUR, minute=EXEC_WINDOW_START_MINUTE, second=0, microsecond=0)
    end_time = dt.replace(hour=EXEC_WINDOW_END_HOUR, minute=EXEC_WINDOW_END_MINUTE, second=0, microsecond=0)
    return start_time <= dt <= end_time

def is_prep_phase(dt: datetime = None) -> bool:
    """Checks if time is in Prep Phase (07:30 to 08:30 EST)."""
    if dt is None:
        dt = get_ny_time()
    else:
        tz = get_ny_timezone()
        if dt.tzinfo is None:
            dt = tz.localize(dt)
        else:
            dt = dt.astimezone(tz)

    if dt.weekday() >= 5:
        return False

    prep_start = dt.replace(hour=PREP_TIME_HOUR, minute=PREP_TIME_MINUTE, second=0, microsecond=0)
    exec_start = dt.replace(hour=EXEC_WINDOW_START_HOUR, minute=EXEC_WINDOW_START_MINUTE, second=0, microsecond=0)
    return prep_start <= dt < exec_start

def is_after_hard_close(dt: datetime = None) -> bool:
    """Checks if time is past 15:45 EST."""
    if dt is None:
        dt = get_ny_time()
    else:
        tz = get_ny_timezone()
        if dt.tzinfo is None:
            dt = tz.localize(dt)
        else:
            dt = dt.astimezone(tz)

    hard_close = dt.replace(hour=HARD_CLOSE_HOUR, minute=HARD_CLOSE_MINUTE, second=0, microsecond=0)
    return dt >= hard_close

def format_ny_timestamp(dt: datetime) -> str:
    """Formats datetime string in NY local format."""
    if dt is None:
        return "N/A"
    tz = get_ny_timezone()
    if dt.tzinfo is None:
        dt = tz.localize(dt)
    else:
        dt = dt.astimezone(tz)
    return dt.strftime("%Y-%m-%d %H:%M:%S EST")

def format_lisbon_timestamp(dt: datetime) -> str:
    """Formats datetime string in Lisbon local format."""
    if dt is None:
        return "N/A"
    tz = get_lisbon_timezone()
    if dt.tzinfo is None:
        dt = tz.localize(dt)
    else:
        dt = dt.astimezone(tz)
    return dt.strftime("%Y-%m-%d %H:%M:%S WEST")
