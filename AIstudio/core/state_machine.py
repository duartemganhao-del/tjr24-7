"""
Finite State Machine (FSM) for TJR Trading Bot
Strictly follows Section 7 Matrix:
01_IDLE -> 02_PRE_PREP -> 03_LEVEL_WATCH -> 04_CONFIRMATION_HUNT -> 05_IN_TRADE
"""

from enum import Enum
from datetime import datetime
from typing import Dict, Any, Optional
from utils.logger import logger

class BotState(Enum):
    IDLE = "01_IDLE"
    PRE_PREP = "02_PRE_PREP"
    LEVEL_WATCH = "03_LEVEL_WATCH"
    CONFIRMATION_HUNT = "04_CONFIRMATION_HUNT"
    IN_TRADE = "05_IN_TRADE"

class TJRStateMachine:
    def __init__(self):
        self.current_state = BotState.IDLE
        self.state_entry_time = datetime.now()
        self.target_level = None
        self.active_signal = None

    def transition_to(self, new_state: BotState, reason: str = ""):
        """Transitions state and records timestamp."""
        old_state = self.current_state
        self.current_state = new_state
        self.state_entry_time = datetime.now()
        logger.info(f"FSM Transition: [{old_state.value}] -> [{new_state.value}] | Reason: {reason}")

    def get_state(self) -> BotState:
        return self.current_state

    def get_state_value(self) -> str:
        return self.current_state.value
