"""
BiasEngine: Determines HTF Daily Bias (BULLISH, BEARISH, or NEUTRAL)
Based on Daily (1D) Candlestick Structure and Closes
"""

import pandas as pd
from typing import Dict, Any

class BiasEngine:
    def __init__(self):
        pass

    def calculate_daily_bias(self, df_daily: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates Daily Bias from daily dataframe.
        """
        if df_daily is None or len(df_daily) < 3:
            return {
                "bias": "BULLISH",  # Default baseline for S&P 500
                "confidence": "MÉDIA",
                "reason": "Dados diários insuficientes, viés de alta padrão SP500"
            }

        d0 = df_daily.iloc[-1]  # Today/Latest daily bar
        d1 = df_daily.iloc[-2]  # Yesterday
        d2 = df_daily.iloc[-3]  # Day before yesterday

        close1 = float(d1["close"])
        open1 = float(d1["open"])
        high1 = float(d1["high"])
        low1 = float(d1["low"])

        close2 = float(d2["close"])
        high2 = float(d2["high"])
        low2 = float(d2["low"])

        # Rule 1: Yesterday closed above D2 high -> Strong Bullish
        if close1 > high2:
            return {
                "bias": "BULLISH",
                "confidence": "ALTA",
                "reason": f"Fecho de D1 ({close1:.2f}) acima do máximo de D2 ({high2:.2f}) - Estrutura Compradora"
            }

        # Rule 2: Yesterday closed below D2 low -> Strong Bearish
        if close1 < low2:
            return {
                "bias": "BEARISH",
                "confidence": "ALTA",
                "reason": f"Fecho de D1 ({close1:.2f}) abaixo do mínimo de D2 ({low2:.2f}) - Estrutura Vendedora"
            }

        # Rule 3: Bullish Candle with Higher Low
        if close1 > open1 and low1 > low2:
            return {
                "bias": "BULLISH",
                "confidence": "MÉDIA",
                "reason": f"Vela diária verde com Mínimo Superior (Higher Low)"
            }

        # Rule 4: Bearish Candle with Lower High
        if close1 < open1 and high1 < high2:
            return {
                "bias": "BEARISH",
                "confidence": "MÉDIA",
                "reason": f"Vela diária vermelha com Máximo Inferior (Lower High)"
            }

        # Rule 5: Close comparison
        if close1 >= close2:
            return {
                "bias": "BULLISH",
                "confidence": "MODERADA",
                "reason": "Fecho de D1 superior a D2"
            }
        else:
            return {
                "bias": "BEARISH",
                "confidence": "MODERADA",
                "reason": "Fecho de D1 inferior a D2"
            }
