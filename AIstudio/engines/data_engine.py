"""
DataEngine: Manages data fetching, timeframe selection (1m, 5m, 10m), and caching.
"""

import pandas as pd
from typing import Dict, Any, Optional
from providers.base_provider import BaseDataProvider
from config import SYMBOL
from utils.logger import logger

class DataEngine:
    def __init__(self, provider: BaseDataProvider, symbol: str = SYMBOL):
        self.provider = provider
        self.symbol = symbol

    def get_candles(self, timeframe: str = "5m", period: str = "5d") -> pd.DataFrame:
        """
        Fetches historical candles for specified timeframe.
        """
        try:
            df = self.provider.fetch_historical_candles(self.symbol, timeframe=timeframe, period=period)
            return df
        except Exception as e:
            logger.error(f"Error fetching candles ({timeframe}): {e}")
            return pd.DataFrame()

    def get_daily_candles(self, days: int = 10) -> pd.DataFrame:
        """Fetches daily candles for HTF analysis."""
        try:
            return self.provider.get_daily_bars(self.symbol, days=days)
        except Exception as e:
            logger.error(f"Error fetching daily candles: {e}")
            return pd.DataFrame()

    def get_latest_quote(self) -> Dict[str, Any]:
        """Fetches latest real-time quote."""
        return self.provider.get_latest_tick(self.symbol)
