"""
SignalEngine: Core Signal Generation & Mandatory TJR Confirmation Pipeline
Flow:
Daily Bias -> HTF Liquidity -> Liquidity Sweep -> MSS M5 -> FVG M1/M5 -> Retest -> Equilibrium -> Signal.
Never generates speculative signals. Maximum 2 signals per day.
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
import pandas as pd
from config import MAX_SIGNALS_PER_DAY, MAX_SPREAD_ALLOWED
from utils.logger import logger
from utils.time_utils import get_lisbon_time, is_silver_bullet_window, format_lisbon_timestamp
from utils.notifications import notify_spread_aborted
from engines.bias_engine import BiasEngine
from engines.liquidity_engine import LiquidityEngine
from engines.structure_engine import StructureEngine
from engines.fvg_engine import FVGEngine
from engines.risk_engine import RiskEngine

class SignalEngine:
    def __init__(self,
                 bias_engine: BiasEngine,
                 liquidity_engine: LiquidityEngine,
                 structure_engine: StructureEngine,
                 fvg_engine: FVGEngine,
                 risk_engine: RiskEngine):
        self.bias_engine = bias_engine
        self.liquidity_engine = liquidity_engine
        self.structure_engine = structure_engine
        self.fvg_engine = fvg_engine
        self.risk_engine = risk_engine

    def evaluate_setup(self,
                       df_m1: pd.DataFrame,
                       df_m5: pd.DataFrame,
                       df_daily: pd.DataFrame,
                       session_info: Dict[str, Any],
                       today_signals_count: int = 0,
                       current_spread: float = 0.25) -> Dict[str, Any]:
        """
        Executes full step-by-step TJR verification flow with Silver Bullet time windows and Spread Security Filter.
        """
        # Rule 0: Max 2 signals per day
        if today_signals_count >= MAX_SIGNALS_PER_DAY:
            return {
                "signal_generated": False,
                "reason": f"Limite máximo de {MAX_SIGNALS_PER_DAY} sinais por sessão já atingido.",
                "today_count": today_signals_count
            }

        # Step 1: Daily Bias
        bias_info = self.bias_engine.calculate_daily_bias(df_daily)
        daily_bias = bias_info["bias"]

        # Step 2: HTF Liquidity Levels
        htf_levels = self.liquidity_engine.calculate_htf_levels(df_m5, df_daily)

        # Step 3: Liquidity Sweeps
        sweeps = self.liquidity_engine.detect_sweeps(df_m5, htf_levels)
        if not sweeps:
            return {
                "signal_generated": False,
                "reason": "Nenhuma Varredura de Liquidez (Liquidity Sweep) com pavio ≥ 35% detetada.",
                "daily_bias": daily_bias,
                "htf_levels": htf_levels
            }

        # Use latest sweep
        sweep = sweeps[-1]
        sweep_type = sweep["type"]  # "BULLISH_SWEEP" or "BEARISH_SWEEP"
        target_direction = "BUY" if sweep_type == "BULLISH_SWEEP" else "SELL"
        expected_trend = "BULLISH" if target_direction == "BUY" else "BEARISH"

        # Step 4: Market Structure Shift (MSS) on M5
        mss_result = self.structure_engine.detect_mss(df_m5, expected_trend)
        if not mss_result["confirmed"]:
            return {
                "signal_generated": False,
                "reason": f"Sweep em {sweep['level_type']} ({sweep['level_price']:.2f}) detetado, mas aguarda confirmação de MSS M5.",
                "daily_bias": daily_bias,
                "htf_levels": htf_levels,
                "sweep": sweep,
                "mss_status": mss_result
            }

        # Step 5: Fair Value Gap (FVG) on M1 or M5
        fvg_result = self.fvg_engine.find_latest_fvg(df_m1, expected_trend)
        if not fvg_result["detected"]:
            # Fallback check on M5
            fvg_result = self.fvg_engine.find_latest_fvg(df_m5, expected_trend)

        if not fvg_result["detected"]:
            return {
                "signal_generated": False,
                "reason": "MSS M5 confirmado, mas nenhum Fair Value Gap (FVG) válido no M1/M5.",
                "daily_bias": daily_bias,
                "htf_levels": htf_levels,
                "sweep": sweep,
                "mss_status": mss_result
            }

        # Step 6: Retest & Equilibrium (Premium / Discount)
        entry_price = fvg_result["midpoint"]
        sweep_extreme = sweep["sweep_extreme"]

        # Calculate Leg Range (from sweep extreme to latest high/low)
        if target_direction == "BUY":
            leg_high = float(df_m5["high"].max())
            leg_low = sweep_extreme
        else:
            leg_high = sweep_extreme
            leg_low = float(df_m5["low"].min())

        eq_eval = self.risk_engine.evaluate_equilibrium(leg_high, leg_low, entry_price, target_direction)

        if not eq_eval["valid"]:
            return {
                "signal_generated": False,
                "reason": f"FVG detetado, mas a entrada ({entry_price:.2f}) está na zona {eq_eval['zone']}. Requer Discount para Compra / Premium para Venda.",
                "daily_bias": daily_bias,
                "htf_levels": htf_levels,
                "sweep": sweep,
                "mss_status": mss_result,
                "fvg_status": fvg_result,
                "equilibrium": eq_eval
            }

        # =========================================================================
        # RULE 1: Time Window Execution Lock (Strict Portugal Lisbon Time / WEST)
        # =========================================================================
        lisbon_now = get_lisbon_time()
        sb_window = is_silver_bullet_window(lisbon_now)
        lisbon_time_str = format_lisbon_timestamp(lisbon_now)

        if not sb_window["is_valid"]:
            # Standby / Dead Zone: Structure is mapped, but entry execution is DENIED!
            return {
                "signal_generated": False,
                "is_dead_zone": True,
                "reason": f"⛔ ZONA MORTA (STANDBY) [{lisbon_time_str}]. Mapeamento em background ativo (Sweep + MSS + FVG), mas permissão de entrada BLOQUEADA fora das janelas Silver Bullet (15:00-16:00 e 19:00-20:00 WEST).",
                "silver_bullet_window": sb_window["window_name"],
                "daily_bias": daily_bias,
                "htf_levels": htf_levels,
                "sweep": sweep,
                "mss_status": mss_result,
                "fvg_status": fvg_result,
                "equilibrium": eq_eval
            }

        # =========================================================================
        # RULE 2: Spread Security Filter Check
        # =========================================================================
        if current_spread > MAX_SPREAD_ALLOWED:
            # Setup is technically valid, but aborted due to abusive spread
            notify_spread_aborted(
                current_spread=current_spread,
                max_allowed=MAX_SPREAD_ALLOWED,
                direction=target_direction,
                entry=entry_price
            )
            return {
                "signal_generated": False,
                "spread_aborted": True,
                "reason": f"⚠️ Setup SMC perfeito detetado em {entry_price:.2f}, mas entrada ABORTADA por spread excessivo (Spread atual: {current_spread:.2f} pts > Máx: {MAX_SPREAD_ALLOWED:.2f} pts).",
                "current_spread": current_spread,
                "max_spread_allowed": MAX_SPREAD_ALLOWED,
                "daily_bias": daily_bias,
                "htf_levels": htf_levels,
                "sweep": sweep,
                "mss_status": mss_result,
                "fvg_status": fvg_result,
                "equilibrium": eq_eval
            }

        # Step 7: Calculate SL, TPs, Position Size
        sl_price = self.risk_engine.calculate_stop_loss(target_direction, sweep_extreme)

        # Opposite Liquidity for TP2 target
        opp_liquidity = None
        if target_direction == "BUY":
            opp_liquidity = htf_levels.get("PDH") or htf_levels.get("London_High")
        else:
            opp_liquidity = htf_levels.get("PDL") or htf_levels.get("London_Low")

        tp_info = self.risk_engine.calculate_take_profits(target_direction, entry_price, sl_price, opp_liquidity)
        pos_size = self.risk_engine.calculate_position_size(entry_price, sl_price)

        # Step 8: Calculate Confidence Score & Checklist
        checklist = [
            {"item": "Daily Bias Alinhado", "passed": (daily_bias == expected_trend), "score": 20},
            {"item": f"Janela Silver Bullet Ativa ({sb_window['window_name']})", "passed": sb_window["is_valid"], "score": 15},
            {"item": "Sweep com Pavio ≥ 35%", "passed": (sweep.get("wick_ratio", 0) >= 0.35), "score": 15},
            {"item": "M5 Market Structure Shift (MSS)", "passed": mss_result["confirmed"], "score": 15},
            {"item": "FVG M1/M5 na Zona Correta", "passed": (fvg_result["detected"] and eq_eval["valid"]), "score": 15},
            {"item": "Filtro de Spread Aprovado", "passed": (current_spread <= MAX_SPREAD_ALLOWED), "score": 10},
            {"item": "Rácio Risco/Retorno ≥ 1:2.0", "passed": (tp_info["tp1_rr"] >= 2.0), "score": 10}
        ]

        total_confidence = sum(item["score"] for item in checklist if item["passed"])

        return {
            "signal_generated": True,
            "signal_type": "COMPRAR AGORA" if target_direction == "BUY" else "VENDER AGORA",
            "direction": target_direction,
            "entry_price": round(entry_price, 2),
            "sl_price": round(sl_price, 2),
            "tp1_price": tp_info["tp1"],
            "tp2_price": tp_info["tp2"],
            "risk_reward_tp1": f"1:{tp_info['tp1_rr']:.1f}",
            "risk_reward_tp2": f"1:{tp_info['tp2_rr']:.1f}",
            "confidence_percentage": total_confidence,
            "checklist": checklist,
            "level_swept": sweep["level_type"],
            "level_price": sweep["level_price"],
            "sweep_wick_ratio": sweep["wick_ratio"],
            "position_contracts": pos_size["contracts"],
            "capital_at_risk": pos_size["capital_at_risk"],
            "fvg_range": [fvg_result["bottom"], fvg_result["top"]],
            "equilibrium": eq_eval,
            "daily_bias": daily_bias,
            "current_spread": current_spread,
            "silver_bullet_window": sb_window["window_name"],
            "timestamp": datetime.now().isoformat()
        }
