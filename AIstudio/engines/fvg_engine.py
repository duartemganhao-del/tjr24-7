"""
FVGEngine: Detects Fair Value Gaps (FVG) and Inversion Fair Value Gaps (iFVG) on M1/M5
Adheres strictly to 3-candle gap logic from TJR Spec Section 4.2.
"""

import pandas as pd
from typing import Dict, List, Any, Optional

class FVGEngine:
    def __init__(self):
        pass

    def find_fvgs(self, df: pd.DataFrame, trend: str) -> List[Dict[str, Any]]:
        """
        Scans dataframe for active (unfilled or recent) Fair Value Gaps.
        """
        if df is None or len(df) < 3:
            return []

        fvgs = []
        recent_df = df.iloc[-30:] # Scan last 30 candles

        for i in range(2, len(recent_df)):
            c1 = recent_df.iloc[i-2]
            c2 = recent_df.iloc[i-1]
            c3 = recent_df.iloc[i]

            c1_high = float(c1["high"])
            c1_low = float(c1["low"])
            c3_high = float(c3["high"])
            c3_low = float(c3["low"])

            # Bullish FVG
            if c3_low > c1_high:
                top = c3_low
                bottom = c1_high
                midpoint = bottom + (top - bottom) / 2.0
                gap_size = round(top - bottom, 2)

                if gap_size >= 0.25: # At least 1 tick gap
                    fvgs.append({
                        "type": "BULLISH_FVG",
                        "top": top,
                        "bottom": bottom,
                        "midpoint": round(midpoint, 2),
                        "gap_size": gap_size,
                        "candle_time": recent_df.index[i],
                        "timestamp": recent_df.index[i],
                        "index": i
                    })

            # Bearish FVG
            elif c3_high < c1_low:
                top = c1_low
                bottom = c3_high
                midpoint = bottom + (top - bottom) / 2.0
                gap_size = round(top - bottom, 2)

                if gap_size >= 0.25: # At least 1 tick gap
                    fvgs.append({
                        "type": "BEARISH_FVG",
                        "top": top,
                        "bottom": bottom,
                        "midpoint": round(midpoint, 2),
                        "gap_size": gap_size,
                        "candle_time": recent_df.index[i],
                        "timestamp": recent_df.index[i],
                        "index": i
                    })

        return fvgs

    def find_latest_fvg(self, df_m1: pd.DataFrame, trend: str) -> Dict[str, Any]:
        """
        Returns the latest FVG matching the desired direction.
        """
        all_fvgs = self.find_fvgs(df_m1, trend)
        target_type = "BULLISH_FVG" if trend == "BULLISH" else "BEARISH_FVG"

        matching = [f for f in all_fvgs if f["type"] == target_type]
        if matching:
            latest = matching[-1]
            return {
                "detected": True,
                "top": latest["top"],
                "bottom": latest["bottom"],
                "midpoint": latest["midpoint"],
                "gap_size": latest["gap_size"],
                "timestamp": latest["candle_time"],
                "type": latest["type"]
            }

        return {
            "detected": False,
            "top": None,
            "bottom": None,
            "midpoint": None,
            "gap_size": 0.0,
            "timestamp": None,
            "type": "NONE"
        }

    def detect_ifvg(self, df: pd.DataFrame, previous_fvgs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detects Inversion Fair Value Gaps (iFVG).
        An iFVG occurs when price closes BEYOND an opposing FVG.
        """
        if df is None or df.empty or not previous_fvgs:
            return []

        ifvgs = []
        latest_close = float(df.iloc[-1]["close"])

        for fvg in previous_fvgs:
            # Bearish FVG breached upward by body close -> Bullish iFVG
            if fvg["type"] == "BEARISH_FVG" and latest_close > fvg["top"]:
                ifvgs.append({
                    "type": "BULLISH_iFVG",
                    "top": fvg["top"],
                    "bottom": fvg["bottom"],
                    "midpoint": fvg["midpoint"],
                    "timestamp": df.index[-1]
                })
            # Bullish FVG breached downward by body close -> Bearish iFVG
            elif fvg["type"] == "BULLISH_FVG" and latest_close < fvg["bottom"]:
                ifvgs.append({
                    "type": "BEARISH_iFVG",
                    "top": fvg["top"],
                    "bottom": fvg["bottom"],
                    "midpoint": fvg["midpoint"],
                    "timestamp": df.index[-1]
                })

        return ifvgs
