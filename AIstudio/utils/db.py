"""
SQLite Database Layer for TJR Trading System
Stores:
1. HTF Liquidity Levels (htf_liquidity_levels)
2. Signal Audit Log (signal_audit)
3. Trade Execution History (trade_execution)
"""

import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from utils.logger import logger

# Use /tmp/ in Streamlit Cloud to avoid read-only filesystem issues
if os.path.exists('/mount/src'):
    DB_PATH = '/tmp/tjr_trading.db'
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), "..", "tjr_trading.db")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes the database schema matching the TJR technical spec."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. HTF Liquidity Levels
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS htf_liquidity_levels (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT UNIQUE NOT NULL,
        pdh_price REAL NOT NULL,
        pdl_price REAL NOT NULL,
        asian_high REAL NOT NULL,
        asian_low REAL NOT NULL,
        london_high REAL NOT NULL,
        london_low REAL NOT NULL,
        calculated_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # 2. Signal Audit Trail
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS signal_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT NOT NULL,
        asset TEXT DEFAULT 'ES' NOT NULL,
        signal_type TEXT CHECK(signal_type IN ('BULLISH', 'BEARISH')),
        level_swept_price REAL NOT NULL,
        level_type TEXT NOT NULL,
        m5_mss_confirmed INTEGER DEFAULT 0,
        m1_fvg_price REAL,
        status TEXT DEFAULT 'PENDING',
        confidence REAL DEFAULT 0.0,
        reasons TEXT,
        timeframe TEXT
    );
    """)

    # 3. Trade Execution History
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trade_execution (
        trade_id TEXT PRIMARY KEY,
        ticket_id TEXT UNIQUE NOT NULL,
        asset TEXT DEFAULT 'ES' NOT NULL,
        direction TEXT CHECK(direction IN ('BUY', 'SELL')),
        entry_time TEXT NOT NULL,
        entry_price REAL NOT NULL,
        initial_sl REAL NOT NULL,
        initial_tp1 REAL NOT NULL,
        initial_tp2 REAL NOT NULL,
        quantity INTEGER NOT NULL,
        status TEXT NOT NULL,
        exit_time TEXT,
        exit_price REAL,
        pnl REAL DEFAULT 0.0,
        risk_reward REAL DEFAULT 0.0,
        confidence REAL DEFAULT 0.0,
        reasons TEXT
    );
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully.")

def save_htf_levels(date_str: str, pdh: float, pdl: float, asian_h: float, asian_l: float, london_h: float, london_l: float):
    """Inserts or updates daily HTF liquidity levels."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO htf_liquidity_levels (date, pdh_price, pdl_price, asian_high, asian_low, london_high, london_low, calculated_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(date) DO UPDATE SET
        pdh_price=excluded.pdh_price,
        pdl_price=excluded.pdl_price,
        asian_high=excluded.asian_high,
        asian_low=excluded.asian_low,
        london_high=excluded.london_high,
        london_low=excluded.london_low,
        calculated_at=excluded.calculated_at;
    """, (date_str, pdh, pdl, asian_h, asian_l, london_h, london_l, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def log_signal_audit(signal_data: Dict[str, Any]):
    """Logs a signal detection into signal_audit."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO signal_audit (timestamp, asset, signal_type, level_swept_price, level_type, m5_mss_confirmed, m1_fvg_price, status, confidence, reasons, timeframe)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        signal_data.get("timestamp", datetime.now().isoformat()),
        signal_data.get("asset", "ES"),
        signal_data.get("signal_type", "BULLISH"),
        signal_data.get("level_swept_price", 0.0),
        signal_data.get("level_type", "PDH"),
        1 if signal_data.get("m5_mss_confirmed") else 0,
        signal_data.get("m1_fvg_price"),
        signal_data.get("status", "ACTIVE"),
        signal_data.get("confidence", 0.0),
        json.dumps(signal_data.get("reasons", [])),
        signal_data.get("timeframe", "5m")
    ))
    conn.commit()
    conn.close()

def get_today_signals(date_str: str) -> List[Dict[str, Any]]:
    """Retrieves signals generated today."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM signal_audit WHERE timestamp LIKE ? ORDER BY id DESC", (f"{date_str}%",))
    rows = cursor.fetchall()
    conn.close()

    result = []
    for r in rows:
        item = dict(r)
        if item.get("reasons"):
            try:
                item["reasons"] = json.loads(item["reasons"])
            except Exception:
                pass
        result.append(item)
    return result

def get_all_trade_history() -> List[Dict[str, Any]]:
    """Retrieves all historical trades."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM trade_execution ORDER BY entry_time DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def save_trade_execution(trade_data: Dict[str, Any]):
    """Saves or updates a trade record in trade_execution."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO trade_execution (trade_id, ticket_id, asset, direction, entry_time, entry_price, initial_sl, initial_tp1, initial_tp2, quantity, status, exit_time, exit_price, pnl, risk_reward, confidence, reasons)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(trade_id) DO UPDATE SET
        status=excluded.status,
        exit_time=excluded.exit_time,
        exit_price=excluded.exit_price,
        pnl=excluded.pnl,
        risk_reward=excluded.risk_reward;
    """, (
        trade_data["trade_id"],
        trade_data["ticket_id"],
        trade_data.get("asset", "ES"),
        trade_data["direction"],
        trade_data["entry_time"],
        trade_data["entry_price"],
        trade_data["initial_sl"],
        trade_data["initial_tp1"],
        trade_data["initial_tp2"],
        trade_data.get("quantity", 1),
        trade_data.get("status", "OPEN"),
        trade_data.get("exit_time"),
        trade_data.get("exit_price"),
        trade_data.get("pnl", 0.0),
        trade_data.get("risk_reward", 0.0),
        trade_data.get("confidence", 0.0),
        json.dumps(trade_data.get("reasons", []))
    ))
    conn.commit()
    conn.close()

# Initialize DB on module import
init_db()