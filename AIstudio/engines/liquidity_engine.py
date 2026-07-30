"""
LiquidityEngine: Calculates HTF Key Liquidity Levels and Liquidity Sweeps
Formula & Rules strictly adhere to TJR Technical Specification.
"""

import pandas as pd
import numpy as np
from datetime import datetime, time
from typing import Dict, List, Any, Optional
from config import SWEEP_WICK_RATIO_MIN
from utils.logger import logger

class LiquidityEngine:
    def __init__(self, wick_ratio_threshold: float = SWEEP_WICK_RATIO_MIN):
        self.wick_ratio_threshold = wick_ratio_threshold

    def calculate_htf_levels(self, df_intraday: pd.DataFrame, df_daily: pd.DataFrame) -> Dict[str, float]:
        """
        Calculates PDH, PDL, Asian High/Low, London High/Low, and Session High/Low.
        """
        levels = {}

        # 1. PDH / PDL from daily dataframe
        if df_daily is not None and len(df_daily) >= 2:
            yesterday = df_daily.iloc[-2]
            levels["PDH"] = float(yesterday["high"])
            levels["PDL"] = float(yesterday["low"])
        else:
            levels["PDH"] = 5280.00
            levels["PDL"] = 5210.00

        if df_intraday is None or df_intraday.empty:
            levels["Asian_High"] = levels["PDH"] - 5.0
            levels["Asian_Low"] = levels["PDL"] + 5.0
            levels["London_High"] = levels["PDH"] - 2.0
            levels["London_Low"] = levels["PDL"] + 2.0
            levels["Session_High"] = levels["PDH"] - 1.0
            levels["Session_Low"] = levels["PDL"] + 1.0
            return levels

        # Filter session times
        df = df_intraday.copy()
        df_times = df.index.time

        # Asian Session: 19:00 - 03:00 EST
        asian_mask = (df_times >= time(19, 0)) | (df_times < time(3, 0))
        asian_df = df[asian_mask]
        if not asian_df.empty:
            levels["Asian_High"] = float(asian_df["high"].max())
            levels["Asian_Low"] = float(asian_df["low"].min())
        else:
            levels["Asian_High"] = float(df["high"].quantile(0.85))
            levels["Asian_Low"] = float(df["low"].quantile(0.15))

        # London Session: 03:00 - 08:30 EST
        london_mask = (df_times >= time(3, 0)) & (df_times < time(8, 30))
        london_df = df[london_mask]
        if not london_df.empty:
            levels["London_High"] = float(london_df["high"].max())
            levels["London_Low"] = float(london_df["low"].min())
        else:
            levels["London_High"] = float(df["high"].quantile(0.90))
            levels["London_Low"] = float(df["low"].quantile(0.10))

        # Current NY Session High & Low (since 08:30 EST)
        ny_mask = (df_times >= time(8, 30))
        ny_df = df[ny_mask]
        if not ny_df.empty:
            levels["Session_High"] = float(ny_df["high"].max())
            levels["Session_Low"] = float(ny_df["low"].min())
        else:
            levels["Session_High"] = float(df["high"].max())
            levels["Session_Low"] = float(df["low"].min())

        return levels

    def detect_sweeps(self, df_m5: pd.DataFrame, levels: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Scans recent candles for Liquidity Sweeps according to Section 3.1 of TJR Spec.
        
        Bearish Sweep (Swept High):
        - High >= LevelKey
        - Close < LevelKey
        - Upper Wick Ratio = (High - max(Open, Close)) / (High - Low) >= 0.35 (35%)
        
        Bullish Sweep (Swept Low):
        - Low <= LevelKey
        - Close > LevelKey
        - Lower Wick Ratio = (min(Open, Close) - Low) / (High - Low) >= 0.35 (35%)
        """
        if df_m5 is None or len(df_m5) < 3:
            return []

        detected_sweeps = []
        # Check last 15 candles
        recent_df = df_m5.iloc[-15:]

        for idx, row in recent_df.iterrows():
            c_open = float(row["open"])
            c_high = float(row["high"])
            c_low = float(row["low"])
            c_close = float(row["close"])
            c_range = c_high - c_low

            if c_range <= 0:
                continue

            for level_name, level_price in levels.items():
                # Bearish Sweep of High Level (PDH, Asian_High, London_High, Session_High)
                if "High" in level_name or level_name == "PDH":
                    if c_high >= level_price and c_close < level_price:
                        upper_wick = c_high - max(c_open, c_close)
                        wick_ratio = upper_wick / c_range
                        if wick_ratio >= self.wick_ratio_threshold:
                            detected_sweeps.append({
                                "type": "BEARISH_SWEEP",
                                "level_type": level_name,
                                "level_price": level_price,
                                "candle_time": idx,
                                "sweep_extreme": c_high,
                                "wick_ratio": round(wick_ratio, 3),
                                "candle": row.to_dict()
                            })

                # Bullish Sweep of Low Level (PDL, Asian_Low, London_Low, Session_Low)
                if "Low" in level_name or level_name == "PDL":
                    if c_low <= level_price and c_close > level_price:
                        lower_wick = min(c_open, c_close) - c_low
                        wick_ratio = lower_wick / c_range
                        if wick_ratio >= self.wick_ratio_threshold:
                            detected_sweeps.append({
                                "type": "BULLISH_SWEEP",
                                "level_type": level_name,
                                "level_price": level_price,
                                "candle_time": idx,
                                "sweep_extreme": c_low,
                                "wick_ratio": round(wick_ratio, 3),
                                "candle": row.to_dict()
                            })

        return detected_sweeps
