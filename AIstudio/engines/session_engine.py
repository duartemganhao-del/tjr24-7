"""
SessionEngine: Time & Price Management, NY Session & Portugal Silver Bullet Windows
"""

from datetime import datetime
from typing import Dict, Any
from utils.time_utils import (
    get_ny_time, get_lisbon_time, is_within_execution_window, is_prep_phase,
    is_after_hard_close, format_ny_timestamp, format_lisbon_timestamp,
    is_silver_bullet_window
)
from config import (
    ASIAN_SESSION_START, ASIAN_SESSION_END,
    LONDON_SESSION_START, LONDON_SESSION_END,
    EXEC_WINDOW_START_HOUR, EXEC_WINDOW_START_MINUTE,
    EXEC_WINDOW_END_HOUR, EXEC_WINDOW_END_MINUTE
)

class SessionEngine:
    def __init__(self):
        pass

    def get_session_info(self, current_dt: datetime = None) -> Dict[str, Any]:
        """
        Returns full session status information for both NY and Portugal Lisbon timezones.
        """
        ny_now = current_dt if current_dt else get_ny_time()
        lisbon_now = get_lisbon_time()

        active = is_within_execution_window(ny_now)
        prep = is_prep_phase(ny_now)
        hard_close = is_after_hard_close(ny_now)

        # Portugal Lisbon Silver Bullet Check (15:00-16:00 & 19:00-20:00 WEST)
        sb_info = is_silver_bullet_window(lisbon_now)
        is_silver_bullet_active = sb_info["is_valid"]
        sb_window_name = sb_info["window_name"]

        hour, minute = ny_now.hour, ny_now.minute

        # Check Kill Zones
        is_ny_killzone = active  # 08:30 - 11:30 EST
        is_asian_session = (hour >= 19 or hour < 3)
        is_london_session = (3 <= hour < 8 or (hour == 8 and minute < 30))

        if is_ny_killzone:
            kill_zone_name = "NY Kill Zone (08:30 - 11:30 EST)"
        elif is_london_session:
            kill_zone_name = "London Session (03:00 - 08:30 EST)"
        elif is_asian_session:
            kill_zone_name = "Asian Session (19:00 - 03:00 EST)"
        else:
            kill_zone_name = "Fora de Kill Zone"

        return {
            "ny_time": ny_now,
            "ny_time_str": format_ny_timestamp(ny_now),
            "lisbon_time": lisbon_now,
            "lisbon_time_str": format_lisbon_timestamp(lisbon_now),
            "session_active": is_silver_bullet_active, # Silver Bullet active for order entries
            "session_status_label": "ATIVA" if is_silver_bullet_active else "ZONA MORTA (STANDBY)",
            "is_silver_bullet_active": is_silver_bullet_active,
            "silver_bullet_window": sb_window_name,
            "is_prep_phase": prep,
            "is_hard_close": hard_close,
            "kill_zone": kill_zone_name,
            "is_ny_killzone": is_ny_killzone
        }
