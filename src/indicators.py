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
    def bollinger_bands(
        data: List[float],
        period: int = 20,
        num_std: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        布林通道 (Bollinger Bands)

        Args:
            data: 價格序列
            period: 計算週期（預設 20）
            num_std: 標準差倍數（預設 2.0）

        Returns:
            (上軌, 中軌, 下軌) 元組
        """
        prices = pd.Series(data)

        middle = prices.rolling(window=period).mean()
        # 使用母體標準差 (ddof=0)，與通道定義一致
        std = prices.rolling(window=period).std(ddof=0)

        upper = middle + num_std * std
        lower = middle - num_std * std

        return upper, middle, lower

    @staticmethod
    def stochastic(
        high: List[float],
        low: List[float],
        close: List[float],
        k_period: int = 14,
        d_period: int = 3
    ) -> Tuple[pd.Series, pd.Series]:
        """
        KD 隨機指標 (Stochastic Oscillator)

        Args:
            high: 最高價序列
            low: 最低價序列
            close: 收盤價序列
            k_period: %K 週期（預設 14）
            d_period: %D 週期（預設 3）

        Returns:
            (%K, %D) 元組
        """
        high_s = pd.Series(high)
        low_s = pd.Series(low)
        close_s = pd.Series(close)

        lowest_low = low_s.rolling(window=k_period).min()
        highest_high = high_s.rolling(window=k_period).max()

        # %K = (收盤 - 區間最低) / (區間最高 - 區間最低) * 100
        denom = highest_high - lowest_low
        percent_k = (close_s - lowest_low) / denom * 100
        # 區間無波動（最高=最低）時避免除以零，定義為 0
        percent_k = percent_k.where(denom != 0, 0.0)

        percent_d = percent_k.rolling(window=d_period).mean()

        return percent_k, percent_d

    @staticmethod
    def atr(
        high: List[float],
        low: List[float],
        close: List[float],
        period: int = 14
    ) -> pd.Series:
        """
        平均真實波幅 (Average True Range, ATR)

        Args:
            high: 最高價序列
            low: 最低價序列
            close: 收盤價序列
            period: 計算週期（預設 14）

        Returns:
            ATR 數列
        """
        high_s = pd.Series(high)
        low_s = pd.Series(low)
        close_s = pd.Series(close)

        prev_close = close_s.shift(1)

        # 真實波幅 = max(當日高低差, |高-昨收|, |低-昨收|)
        tr = pd.concat([
            high_s - low_s,
            (high_s - prev_close).abs(),
            (low_s - prev_close).abs(),
        ], axis=1).max(axis=1)

        return tr.rolling(window=period).mean()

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