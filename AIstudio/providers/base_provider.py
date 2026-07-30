"""
Abstract DataProvider Base Class
Allows seamless substitution of data sources (e.g. yfinance -> Twelve Data -> Interactive Brokers)
"""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any, Optional

class BaseDataProvider(ABC):
    """
    Abstract interface for market data retrieval.
    Must be implemented by any concrete data provider module.
    """

    @abstractmethod
    def fetch_historical_candles(self, symbol: str, timeframe: str, period: str = "5d") -> pd.DataFrame:
        """
        Fetches historical candlestick data.
        Returns DataFrame with columns: ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        Index should be DatetimeIndex in America/New_York timezone.
        """
        pass

    @abstractmethod
    def get_latest_tick(self, symbol: str) -> Dict[str, Any]:
        """
        Retrieves the latest tick / quote for the symbol.
        Returns dict with: {'symbol', 'timestamp', 'bid', 'ask', 'last_price', 'volume'}
        """
        pass

    @abstractmethod
    def get_daily_bars(self, symbol: str, days: int = 10) -> pd.DataFrame:
        """
        Fetches daily bars (1D timeframe) for Daily Bias and HTF level calculation (PDH, PDL).
        """
        pass
