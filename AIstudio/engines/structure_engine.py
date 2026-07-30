"""
StructureEngine: Detects Fractal Swing Points, Market Structure Shift (MSS), and Break of Structure (BOS)
Follows exact 5-candle fractal definition and body-close MSS confirmation from TJR Spec 4.1.
"""

import pandas as pd
from typing import Dict, List, Any, Optional
from utils.logger import logger

class StructureEngine:
    def __init__(self):
        pass

    def find_swing_points(self, df: pd.DataFrame) -> Dict[str, List[Dict[str, Any]]]:
        """
        Identifies 5-candle Fractal Swing Highs and Swing Lows.
        Candle 3 is extreme relative to Candle 1, 2, 4, 5.
        """
        swing_highs = []
        swing_lows = []

        if df is None or len(df) < 5:
            return {"swing_highs": swing_highs, "swing_lows": swing_lows}

        # Loop through candles excluding outer boundaries
        for i in range(2, len(df) - 2):
            c1, c2, c3, c4, c5 = df.iloc[i-2], df.iloc[i-1], df.iloc[i], df.iloc[i+1], df.iloc[i+2]
            
            # 5-candle Swing High
            if (c3["high"] > c1["high"] and c3["high"] > c2["high"] and 
                c3["high"] > c4["high"] and c3["high"] > c5["high"]):
                swing_highs.append({
                    "index": i,
                    "timestamp": df.index[i],
                    "price": float(c3["high"])
                })

            # 5-candle Swing Low
            if (c3["low"] < c1["low"] and c3["low"] < c2["low"] and 
                c3["low"] < c4["low"] and c3["low"] < c5["low"]):
                swing_lows.append({
                    "index": i,
                    "timestamp": df.index[i],
                    "price": float(c3["low"])
                })

        return {"swing_highs": swing_highs, "swing_lows": swing_lows}

    def detect_mss(self, df_m5: pd.DataFrame, trend_type: str) -> Dict[str, Any]:
        """
        Detects Market Structure Shift (MSS) on M5 according to TJR Spec Section 4.1.
        
        BEARISH MSS:
        1. Find last Swing Low prior to sweep.
        2. Verify if latest M5 candle CLOSED body below that Swing Low.
        
        BULLISH MSS:
        1. Find last Swing High prior to sweep.
        2. Verify if latest M5 candle CLOSED body above that Swing High.
        """
        swings = self.find_swing_points(df_m5)
        latest_close = float(df_m5.iloc[-1]["close"])

        if trend_type == "BEARISH":
            # Search for Swing Lows
            if swings["swing_lows"]:
                last_swing_low = swings["swing_lows"][-1]
                trigger_price = last_swing_low["price"]
                
                # Check if latest candle closed below Swing Low
                if latest_close < trigger_price:
                    return {
                        "confirmed": True,
                        "type": "BEARISH_MSS",
                        "trigger_price": trigger_price,
                        "break_candle_time": df_m5.index[-1],
                        "description": f"M5 Fecho ({latest_close:.2f}) abaixo do Swing Low ({trigger_price:.2f})"
                    }
                else:
                    return {
                        "confirmed": False,
                        "type": "BEARISH_MSS",
                        "trigger_price": trigger_price,
                        "description": f"Preço próximo do Swing Low ({trigger_price:.2f}), aguardando fecho de corpo"
                    }

        elif trend_type == "BULLISH":
            # Search for Swing Highs
            if swings["swing_highs"]:
                last_swing_high = swings["swing_highs"][-1]
                trigger_price = last_swing_high["price"]
                
                # Check if latest candle closed above Swing High
                if latest_close > trigger_price:
                    return {
                        "confirmed": True,
                        "type": "BULLISH_MSS",
                        "trigger_price": trigger_price,
                        "break_candle_time": df_m5.index[-1],
                        "description": f"M5 Fecho ({latest_close:.2f}) acima do Swing High ({trigger_price:.2f})"
                    }
                else:
                    return {
                        "confirmed": False,
                        "type": "BULLISH_MSS",
                        "trigger_price": trigger_price,
                        "description": f"Preço próximo do Swing High ({trigger_price:.2f}), aguardando fecho de corpo"
                    }

        return {
            "confirmed": False,
            "type": "NONE",
            "trigger_price": None,
            "description": "Nenhum ponto de Swing identificado para MSS"
        }

    def detect_bos(self, df: pd.DataFrame, trend: str) -> Dict[str, Any]:
        """Detects Break of Structure (BOS) for trend continuation."""
        swings = self.find_swing_points(df)
        latest_close = float(df.iloc[-1]["close"])

        if trend == "BULLISH" and swings["swing_highs"]:
            last_sh = swings["swing_highs"][-1]["price"]
            if latest_close > last_sh:
                return {"confirmed": True, "type": "BULLISH_BOS", "price": last_sh}
        elif trend == "BEARISH" and swings["swing_lows"]:
            last_sl = swings["swing_lows"][-1]["price"]
            if latest_close < last_sl:
                return {"confirmed": True, "type": "BEARISH_BOS", "price": last_sl}

        return {"confirmed": False, "type": "NONE", "price": None}
