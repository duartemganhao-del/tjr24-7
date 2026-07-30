"""
TJREngineOrchestrator: Master Controller connecting all analysis engines,
Finite State Machine, and Data Providers for S&P 500.
"""

import pandas as pd
from datetime import datetime
from typing import Dict, Any, Optional, List
from config import SYMBOL, MAX_SIGNALS_PER_DAY, MAX_SPREAD_ALLOWED
from utils.logger import logger
from utils.time_utils import get_ny_time, get_lisbon_time
from utils.db import save_htf_levels, log_signal_audit, get_today_signals, save_trade_execution
from utils.notifications import notify_order_execution, notify_trade_closed
from providers.yfinance_provider import YFinanceProvider
from engines.data_engine import DataEngine
from engines.session_engine import SessionEngine
from engines.bias_engine import BiasEngine
from engines.liquidity_engine import LiquidityEngine
from engines.structure_engine import StructureEngine
from engines.fvg_engine import FVGEngine
from engines.orderblock_engine import OrderBlockEngine
from engines.risk_engine import RiskEngine
from engines.signal_engine import SignalEngine
from engines.alert_engine import AlertEngine
from core.state_machine import TJRStateMachine, BotState

class TJREngineOrchestrator:
    def __init__(self, provider=None, symbol: str = SYMBOL):
        self.symbol = symbol
        self.provider = provider if provider else YFinanceProvider(symbol)
        
        # Initialize Engines
        self.data_engine = DataEngine(self.provider, symbol)
        self.session_engine = SessionEngine()
        self.bias_engine = BiasEngine()
        self.liquidity_engine = LiquidityEngine()
        self.structure_engine = StructureEngine()
        self.fvg_engine = FVGEngine()
        self.orderblock_engine = OrderBlockEngine()
        self.risk_engine = RiskEngine()
        
        self.signal_engine = SignalEngine(
            self.bias_engine,
            self.liquidity_engine,
            self.structure_engine,
            self.fvg_engine,
            self.risk_engine
        )
        self.alert_engine = AlertEngine()
        self.fsm = TJRStateMachine()

        # Engine State Tracking
        self.htf_levels = {}
        self.daily_bias_info = {}
        self.current_signal = None
        self.active_trade = None
        self.active_alert = None
        self.today_signals_count = 0
        self.signals_history = []

    def update_cycle(self, timeframe: str = "5m") -> Dict[str, Any]:
        """
        Runs one full analysis cycle across all engines.
        """
        ny_now = get_ny_time()
        lisbon_now = get_lisbon_time()
        date_str = ny_now.strftime("%Y-%m-%d")

        # 1. Fetch market data & real-time quote
        df_intraday = self.data_engine.get_candles(timeframe=timeframe, period="5d")
        df_m1 = self.data_engine.get_candles(timeframe="1m", period="2d")
        df_daily = self.data_engine.get_daily_candles(days=10)
        tick_quote = self.data_engine.get_latest_quote()

        # Calculate real-time spread
        bid_price = tick_quote.get("bid", 0.0)
        ask_price = tick_quote.get("ask", 0.0)
        last_price = tick_quote.get("last_price", 0.0)
        if ask_price > 0 and bid_price > 0:
            current_spread = round(ask_price - bid_price, 2)
        else:
            current_spread = 0.25

        # 2. Session Info (Portugal Lisbon & NY)
        session_info = self.session_engine.get_session_info(ny_now)

        # 3. Calculate Daily Bias
        self.daily_bias_info = self.bias_engine.calculate_daily_bias(df_daily)

        # 4. Calculate HTF Liquidity Levels
        self.htf_levels = self.liquidity_engine.calculate_htf_levels(df_intraday, df_daily)
        
        # Save HTF levels to DB
        save_htf_levels(
            date_str,
            self.htf_levels.get("PDH", 0.0),
            self.htf_levels.get("PDL", 0.0),
            self.htf_levels.get("Asian_High", 0.0),
            self.htf_levels.get("Asian_Low", 0.0),
            self.htf_levels.get("London_High", 0.0),
            self.htf_levels.get("London_Low", 0.0)
        )

        # 5. Detect Sweeps & Structure
        sweeps = self.liquidity_engine.detect_sweeps(df_intraday, self.htf_levels)
        swings = self.structure_engine.find_swing_points(df_intraday)
        last_mss = self.structure_engine.detect_mss(df_intraday, self.daily_bias_info["bias"])
        last_bos = self.structure_engine.detect_bos(df_intraday, self.daily_bias_info["bias"])
        
        # 6. Detect FVGs and Order Blocks
        fvgs = self.fvg_engine.find_fvgs(df_intraday, self.daily_bias_info["bias"])
        ifvgs = self.fvg_engine.detect_ifvg(df_intraday, fvgs)
        latest_fvg = self.fvg_engine.find_latest_fvg(df_m1 if not df_m1.empty else df_intraday, self.daily_bias_info["bias"])
        order_blocks = self.orderblock_engine.find_order_blocks(df_intraday)

        # Monitor Active Open Trade (Rule 1: Remains active in Dead Zones until SL/TP)
        if self.active_trade and self.active_trade.get("status") == "OPEN":
            direction = self.active_trade["direction"]
            sl = self.active_trade["initial_sl"]
            tp1 = self.active_trade["initial_tp1"]

            is_tp_hit = (direction == "BUY" and last_price >= tp1) or (direction == "SELL" and last_price <= tp1)
            is_sl_hit = (direction == "BUY" and last_price <= sl) or (direction == "SELL" and last_price >= sl)

            if is_tp_hit or is_sl_hit:
                status_res = "TP1_HIT" if is_tp_hit else "SL_HIT"
                pnl = 500.0 if is_tp_hit else -250.0
                reason = "Take Profit 1 Atingido" if is_tp_hit else "Stop Loss Atingido"
                self.active_trade["status"] = status_res
                notify_trade_closed(
                    ticket_id=self.active_trade["ticket_id"],
                    direction=direction,
                    exit_price=last_price,
                    pnl=pnl,
                    reason=reason
                )
                logger.info(f"Open Trade Closed: {status_res} at {last_price}")
                self.active_trade = None

        # Update FSM State according to active trade, session, and sweeps
        if self.active_trade and self.active_trade.get("status") == "OPEN":
            self.fsm.transition_to(BotState.IN_TRADE, f"Posição Ativa Mantida até TP/SL (Horário: {session_info['silver_bullet_window']})")
        elif session_info["session_active"]:
            if sweeps and not last_mss["confirmed"]:
                self.fsm.transition_to(BotState.CONFIRMATION_HUNT, "Liquidity Sweep detetado em Silver Bullet Window, caçando MSS M5")
            else:
                self.fsm.transition_to(BotState.LEVEL_WATCH, f"Sessão Silver Bullet Aberta ({session_info['silver_bullet_window']})")
        elif session_info["is_prep_phase"]:
            self.fsm.transition_to(BotState.PRE_PREP, "Fase de Preparação Diária")
        else:
            self.fsm.transition_to(BotState.IDLE, f"Zona Morta / Standby ({session_info['silver_bullet_window']})")

        # 7. Evaluate Signal Generation Pipeline with Lisbon Time & Spread Filter
        today_db_signals = get_today_signals(date_str)
        self.today_signals_count = len(today_db_signals)

        signal_result = self.signal_engine.evaluate_setup(
            df_m1=df_m1 if not df_m1.empty else df_intraday,
            df_m5=df_intraday,
            df_daily=df_daily,
            session_info=session_info,
            today_signals_count=self.today_signals_count,
            current_spread=current_spread
        )

        if signal_result.get("signal_generated"):
            # Check if this signal is new
            if not self.current_signal or self.current_signal.get("timestamp") != signal_result["timestamp"]:
                self.current_signal = signal_result
                log_signal_audit(signal_result)
                
                # Dispatch Telegram Mobile Notification
                notify_order_execution(
                    direction=signal_result["direction"],
                    entry=signal_result["entry_price"],
                    sl=signal_result["sl_price"],
                    tp1=signal_result["tp1_price"],
                    tp2=signal_result["tp2_price"],
                    confidence=signal_result["confidence_percentage"],
                    asset="ES (S&P 500)"
                )

                # Create trade execution record
                trade_record = {
                    "trade_id": f"TJR-{date_str}-{self.today_signals_count + 1}",
                    "ticket_id": f"ES-{int(datetime.now().timestamp())}",
                    "asset": "ES",
                    "direction": signal_result["direction"],
                    "entry_time": signal_result["timestamp"],
                    "entry_price": signal_result["entry_price"],
                    "initial_sl": signal_result["sl_price"],
                    "initial_tp1": signal_result["tp1_price"],
                    "initial_tp2": signal_result["tp2_price"],
                    "quantity": signal_result["position_contracts"],
                    "status": "OPEN",
                    "risk_reward": signal_result["risk_reward_tp1"],
                    "confidence": signal_result["confidence_percentage"],
                    "reasons": [c["item"] for c in signal_result["checklist"] if c["passed"]]
                }
                save_trade_execution(trade_record)
                self.active_trade = trade_record
                self.today_signals_count += 1

        # Format Alert Payload
        self.active_alert = self.alert_engine.format_alert_payload(self.current_signal, timeframe=timeframe)

        # Return full state bundle for UI
        return {
            "ny_time": session_info["ny_time_str"],
            "lisbon_time": session_info["lisbon_time_str"],
            "session_info": session_info,
            "fsm_state": self.fsm.get_state_value(),
            "daily_bias": self.daily_bias_info,
            "htf_levels": self.htf_levels,
            "sweeps": sweeps,
            "swings": swings,
            "last_mss": last_mss,
            "last_bos": last_bos,
            "fvgs": fvgs,
            "ifvgs": ifvgs,
            "latest_fvg": latest_fvg,
            "order_blocks": order_blocks,
            "signal_result": signal_result,
            "active_alert": self.active_alert,
            "today_signals_count": self.today_signals_count,
            "current_spread": current_spread,
            "max_spread_allowed": MAX_SPREAD_ALLOWED,
            "active_trade": self.active_trade,
            "df_intraday": df_intraday,
            "df_m1": df_m1,
            "tick_quote": tick_quote
        }
