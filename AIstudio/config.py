"""
TJR Algorithmic System V1.6 - Configuration File
Asset: S&P 500 (ES / ^GSPC / SPY)
"""

import os

# Asset Configuration
SYMBOL = "ES=F"           # E-mini S&P 500 Futures on yfinance (fallback: ^GSPC or SPY)
SECONDARY_SYMBOL = "^GSPC" # S&P 500 Index
TICK_SIZE = 0.25           # ES tick size = 0.25 points
TICK_VALUE = 12.50         # $12.50 per tick per contract for full ES
POINT_VALUE = 50.0         # $50.00 per point per contract

# Risk & Account Settings
DEFAULT_ACCOUNT_BALANCE = 100000.0  # Default $100k account
RISK_PERCENTAGE = 0.01             # 1.0% risk per trade
SL_BUFFER_TICKS = 2                # 2 ticks beyond sweep candle extreme
TP1_RR = 2.0                       # 1:2 Risk:Reward for TP1 (50% partial)
TP2_RR = 3.5                       # 1:3.5 Risk:Reward for TP2 (50% runner)
BE_TRIGGER_RR = 1.5                # Move SL to Breakeven at 1.5 R:R
MAX_SIGNALS_PER_DAY = 2            # Strictly maximum 2 signals per day
MAX_DAILY_LOSS_USD = -2000.00      # Max daily drawdown threshold ($2,000)

# Spread Security Filter
MAX_SPREAD_ALLOWED = float(os.getenv("MAX_SPREAD_ALLOWED", "0.50")) # Max 0.50 S&P points (2 ticks)

# Time & Session Settings (America/New_York and Europe/Lisbon Timezones)
NY_TIMEZONE = "America/New_York"
LISBON_TIMEZONE = os.getenv("LISBON_TIMEZONE", "Europe/Lisbon")

# Silver Bullet Execution Windows (Strict Portugal Time WEST)
AM_SILVER_BULLET_START_HOUR = 15   # 15:00 WEST
AM_SILVER_BULLET_START_MIN = 0
AM_SILVER_BULLET_END_HOUR = 16     # 16:00 WEST
AM_SILVER_BULLET_END_MIN = 0

PM_SILVER_BULLET_START_HOUR = 19   # 19:00 WEST
PM_SILVER_BULLET_START_MIN = 0
PM_SILVER_BULLET_END_HOUR = 20     # 20:00 WEST
PM_SILVER_BULLET_END_MIN = 0

PREP_TIME_HOUR = 7
PREP_TIME_MINUTE = 30              # 07:30 EST Prep
EXEC_WINDOW_START_HOUR = 8
EXEC_WINDOW_START_MINUTE = 30      # 08:30 EST Execution Start (NY Kill Zone)
EXEC_WINDOW_END_HOUR = 11
EXEC_WINDOW_END_MINUTE = 30        # 11:30 EST Execution End
HARD_CLOSE_HOUR = 15
HARD_CLOSE_MINUTE = 45             # 15:45 EST Hard Close

# Telegram Mobile Notifications Settings
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
ENABLE_TELEGRAM_NOTIFICATIONS = os.getenv("ENABLE_TELEGRAM_NOTIFICATIONS", "true").lower() == "true"

# Session Windows for Liquidity Levels
ASIAN_SESSION_START = (19, 0)      # 19:00 EST (Previous Day)
ASIAN_SESSION_END = (3, 0)         # 03:00 EST
LONDON_SESSION_START = (3, 0)      # 03:00 EST
LONDON_SESSION_END = (8, 30)       # 08:30 EST

# Strategy Filters
SWEEP_WICK_RATIO_MIN = 0.35        # Minimum 35% wick ratio for valid sweep
CONFIRMATION_TIMEOUT_MINS = 15     # Cancel setup if no MSS/FVG within 15 minutes of sweep

# UI Refresh Settings
AUTO_REFRESH_INTERVAL_SEC = 10     # Refresh interval in seconds for live stream
