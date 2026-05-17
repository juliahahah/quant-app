#!/usr/bin/env python3
"""
技術指標計算模組
使用 pandas 和 numpy 實作 MA、RSI、MACD 等技術指標
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Tuple


class TechnicalIndicators:
    """技術指標計算器"""

    @staticmethod
    def sma(data: List[float], period: int = 20) -> pd.Series:
        """
        簡單移動平均線 (Simple Moving Average, SMA)

        Args:
            data: 價格序列
            period: 計算週期

        Returns:
            移動平均線數列
        """
        return pd.Series(data).rolling(window=period).mean()

    @staticmethod
    def ema(data: List[float], period: int = 20) -> pd.Series:
        """
        指數移動平均線 (Exponential Moving Average, EMA)

        Args:
            data: 價格序列
            period: 計算週期

        Returns:
            EMA 數列
        """
        return pd.Series(data).ewm(span=period, adjust=False).mean()

    @staticmethod
    def rsi(data: List[float], period: int = 14) -> pd.Series:
        """
        相對強弱指數 (Relative Strength Index, RSI)

        Args:
            data: 價格序列
            period: 計算週期

        Returns:
            RSI 數列
        """
        prices = pd.Series(data)

        # 計算價格變動
        delta = prices.diff()

        # 計算上漲與下跌
        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        # 計算平均漲跌
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        # 計算 RS 和 RSI
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    @staticmethod
    def macd(
        data: List[float],
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        MACD 指標 (Moving Average Convergence Divergence)

        Args:
            data: 價格序列
            fast_period: 快線週期（預設 12）
            slow_period: 慢線週期（預設 26）
            signal_period: 訊號線週期（預設 9）

        Returns:
            (MACD線, 訊號線, 柱狀圖) 元組
        """
        prices = pd.Series(data)

        # 計算快速和慢速 EMA
        ema_fast = prices.ewm(span=fast_period, adjust=False).mean()
        ema_slow = prices.ewm(span=slow_period, adjust=False).mean()

        # 計算 MACD 線
        macd_line = ema_fast - ema_slow

        # 計算訊號線
        signal_line = macd_line.ewm(span=signal_period, adjust=False).mean()

        # 計算柱狀圖
        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    @staticmethod
    def calculate_all(
        data: List[float],
        sma_period: int = 20,
        ema_period: int = 20,
        rsi_period: int = 14,
        macd_fast: int = 12,
        macd_slow: int = 26,
        macd_signal: int = 9
    ) -> Dict[str, pd.Series]:
        """
        計算所有常用技術指標

        Args:
            data: 價格序列
            sma_period: SMA 週期
            ema_period: EMA 週期
            rsi_period: RSI 週期
            macd_fast: MACD 快線週期
            macd_slow: MACD 慢線週期
            macd_signal: MACD 訊號線週期

        Returns:
            包含所有指標的字典
        """
        return {
            "sma": TechnicalIndicators.sma(data, sma_period),
            "ema": TechnicalIndicators.ema(data, ema_period),
            "rsi": TechnicalIndicators.rsi(data, rsi_period),
            "macd": TechnicalIndicators.macd(data, macd_fast, macd_slow, macd_signal),
        }

    @staticmethod
    def get_latest_indicator(
        data: List[float],
        indicator_name: str,
        **kwargs
    ) -> float:
        """
        取得最新的技術指標值

        Args:
            data: 價格序列
            indicator_name: 指標名稱 (sma, ema, rsi, macd)
            **kwargs: 指標參數

        Returns:
            最新指標值
        """
        indicators = TechnicalIndicators.calculate_all(data, **kwargs)

        if indicator_name not in indicators:
            raise ValueError(f"Unknown indicator: {indicator_name}")

        return indicators[indicator_name].iloc[-1]