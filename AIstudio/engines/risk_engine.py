"""
RiskEngine: Position Sizing, Stop Loss, Take Profit 1 & 2, and Premium/Discount Equilibrium
Strictly follows TJR Specification Section 5 & 6.
"""

import math
from typing import Dict, Any, Optional
from config import TICK_SIZE, TICK_VALUE, POINT_VALUE, SL_BUFFER_TICKS, TP1_RR, TP2_RR, DEFAULT_ACCOUNT_BALANCE, RISK_PERCENTAGE
from utils.logger import logger

class RiskEngine:
    def __init__(self,
                 tick_size: float = TICK_SIZE,
                 tick_value: float = TICK_VALUE,
                 account_balance: float = DEFAULT_ACCOUNT_BALANCE,
                 risk_percentage: float = RISK_PERCENTAGE):
        self.tick_size = tick_size
        self.tick_value = tick_value
        self.account_balance = account_balance
        self.risk_percentage = risk_percentage

    def calculate_stop_loss(self, direction: str, sweep_extreme: float) -> float:
        """
        Calculates Stop Loss exactly 2 ticks beyond the sweep candle extreme.
        Never ATR, never fixed values.
        """
        buffer_distance = SL_BUFFER_TICKS * self.tick_size  # 2 * 0.25 = 0.50 points
        if direction.upper() in ["BUY", "BULLISH"]:
            # SL is 2 ticks below the sweep low
            return round(sweep_extreme - buffer_distance, 2)
        else:
            # SL is 2 ticks above the sweep high
            return round(sweep_extreme + buffer_distance, 2)

    def calculate_take_profits(self, direction: str, entry_price: float, sl_price: float, opposite_liquidity: Optional[float] = None) -> Dict[str, float]:
        """
        Calculates TP1 (1:2 R:R) and TP2 (1:3.5 R:R or opposite liquidity).
        """
        risk_points = abs(entry_price - sl_price)

        if direction.upper() in ["BUY", "BULLISH"]:
            tp1 = entry_price + (TP1_RR * risk_points)
            tp2_calculated = entry_price + (TP2_RR * risk_points)
            if opposite_liquidity and opposite_liquidity > entry_price:
                tp2 = min(tp2_calculated, opposite_liquidity)
            else:
                tp2 = tp2_calculated
        else:
            tp1 = entry_price - (TP1_RR * risk_points)
            tp2_calculated = entry_price - (TP2_RR * risk_points)
            if opposite_liquidity and opposite_liquidity < entry_price:
                tp2 = max(tp2_calculated, opposite_liquidity)
            else:
                tp2 = tp2_calculated

        return {
            "tp1": round(tp1, 2),
            "tp2": round(tp2, 2),
            "risk_points": round(risk_points, 2),
            "tp1_rr": TP1_RR,
            "tp2_rr": round(abs(tp2 - entry_price) / max(risk_points, 0.01), 2)
        }

    def calculate_position_size(self, entry_price: float, sl_price: float, balance: Optional[float] = None) -> Dict[str, Any]:
        """
        Calculates exact contract size based on risk percentage and SL distance in ticks.
        Formula from TJR Spec 6.1:
        capital_at_risk = account_balance * risk_percentage
        sl_distance_ticks = abs(entry - sl) / tick_size
        contracts = math.floor(capital_at_risk / (sl_distance_ticks * tick_value))
        """
        acct = balance if balance else self.account_balance
        capital_at_risk = acct * self.risk_percentage
        risk_points = abs(entry_price - sl_price)
        sl_ticks = risk_points / self.tick_size

        if sl_ticks <= 0:
            return {"contracts": 0, "capital_at_risk": capital_at_risk, "risk_points": 0}

        raw_size = capital_at_risk / (sl_ticks * self.tick_value)
        contracts = math.floor(raw_size)

        return {
            "contracts": max(contracts, 1),
            "capital_at_risk": round(capital_at_risk, 2),
            "risk_points": round(risk_points, 2),
            "sl_ticks": int(sl_ticks)
        }

    def evaluate_equilibrium(self, leg_high: float, leg_low: float, entry_price: float, direction: str) -> Dict[str, Any]:
        """
        Evaluates if entry price is in Discount (for Long) or Premium (for Short).
        TJR Spec Section 5.1:
        Leg Range = High_Extreme - Low_Extreme
        Equilibrium Price = Low_Extreme + 0.5 * Leg_Range
        Buy valid if Entry <= Equilibrium
        Sell valid if Entry >= Equilibrium
        """
        leg_range = leg_high - leg_low
        equilibrium = leg_low + 0.5 * leg_range

        if direction.upper() in ["BUY", "BULLISH"]:
            is_valid = entry_price <= equilibrium
            zone_name = "DISCOUNT" if is_valid else "PREMIUM (Inválido para Compra)"
        else:
            is_valid = entry_price >= equilibrium
            zone_name = "PREMIUM" if is_valid else "DISCOUNT (Inválido para Venda)"

        return {
            "valid": is_valid,
            "zone": zone_name,
            "equilibrium": round(equilibrium, 2),
            "leg_range": round(leg_range, 2)
        }
