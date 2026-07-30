"""
OrderBlockEngine: Detects Bullish and Bearish Order Blocks (OB)
Order Block = Last opposite candle prior to an aggressive expansion / MSS.
"""

import pandas as pd
from typing import Dict, List, Any, Optional

class OrderBlockEngine:
    def __init__(self):
        pass

    def find_order_blocks(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Scans dataframe for active Order Blocks.
        """
        if df is None or len(df) < 5:
            return []

        obs = []
        recent_df = df.iloc[-30:]

        for i in range(1, len(recent_df) - 2):
            c0 = recent_df.iloc[i-1]
            c1 = recent_df.iloc[i]     # Candidate OB candle
            c2 = recent_df.iloc[i+1]   # Expansion candle
            c3 = recent_df.iloc[i+2]   # Continuation

            c1_open, c1_close = float(c1["open"]), float(c1["close"])
            c1_high, c1_low = float(c1["high"]), float(c1["low"])
            c2_close = float(c2["close"])
            c2_open = float(c2["open"])

            # Bullish OB: Last down candle (close < open) before strong upward expansion (c2_close > c1_high)
            if c1_close < c1_open and (c2_close - c2_open) > 2.0 and c2_close > c1_high:
                obs.append({
                    "type": "BULLISH_OB",
                    "top": c1_high,
                    "bottom": c1_low,
                    "open": c1_open,
                    "close": c1_close,
                    "timestamp": recent_df.index[i]
                })

            # Bearish OB: Last up candle (close > open) before strong downward expansion (c2_close < c1_low)
            elif c1_close > c1_open and (c1_open - c2_close) > 2.0 and c2_close < c1_low:
                obs.append({
                    "type": "BEARISH_OB",
                    "top": c1_high,
                    "bottom": c1_low,
                    "open": c1_open,
                    "close": c1_close,
                    "timestamp": recent_df.index[i]
                })

        return obs
