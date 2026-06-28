#!/usr/bin/env python3
"""
風險指標模組
由報酬率序列計算常用的風險／績效評估指標：
Sharpe、Sortino、最大回撤、年化波動率。

設計為純函數，輸入為「期間報酬率」序列（例如每日報酬率），
不引入新依賴，僅使用 numpy / pandas。
本模組為風險指標的單一真相來源（single source of truth）：
backtester.py 的 Sharpe / 最大回撤改為呼叫此處，
統一採樣本標準差（ddof=1）、無風險利率預設 0、年化採 sqrt(periods_per_year)。
"""

import numpy as np
import pandas as pd
from typing import List


def annualized_volatility(returns: List[float], periods_per_year: int = 252) -> float:
    """
    年化波動率

    Args:
        returns: 期間報酬率序列（例如每日報酬率，0.01 表示 +1%）
        periods_per_year: 一年的期數（日線為 252）

    Returns:
        年化波動率（標準差 * sqrt(periods_per_year)）
    """
    r = pd.Series(returns, dtype="float64")
    if len(r) == 0:
        return 0.0
    return float(r.std(ddof=1) * np.sqrt(periods_per_year))


def sharpe_ratio(
    returns: List[float],
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    夏普比率 (Sharpe Ratio)

    Args:
        returns: 期間報酬率序列
        risk_free_rate: 每期無風險利率（與 returns 同頻率，預設 0）
        periods_per_year: 一年的期數（年化用）

    Returns:
        年化夏普比率；波動率為 0 或樣本不足時回傳 0.0
    """
    r = pd.Series(returns, dtype="float64")
    if len(r) < 2:
        return 0.0
    excess = r - risk_free_rate
    std = excess.std(ddof=1)
    if std == 0:
        return 0.0
    return float(excess.mean() / std * np.sqrt(periods_per_year))


def sortino_ratio(
    returns: List[float],
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252
) -> float:
    """
    索提諾比率 (Sortino Ratio)

    與 Sharpe 類似，但分母只計算「下檔波動」（負超額報酬的標準差），
    不懲罰上漲的波動。

    Args:
        returns: 期間報酬率序列
        risk_free_rate: 每期無風險利率（預設 0）
        periods_per_year: 一年的期數（年化用）

    Returns:
        年化索提諾比率；無下檔波動或樣本不足時回傳 0.0
    """
    r = pd.Series(returns, dtype="float64")
    if len(r) < 2:
        return 0.0
    excess = r - risk_free_rate
    downside = excess[excess < 0]
    if len(downside) == 0:
        return 0.0
    # 下檔標準差：以 0 為基準的均方根
    downside_std = np.sqrt((downside ** 2).mean())
    if downside_std == 0:
        return 0.0
    return float(excess.mean() / downside_std * np.sqrt(periods_per_year))


def max_drawdown(returns: List[float]) -> float:
    """
    最大回撤 (Maximum Drawdown)

    由報酬率序列推出權益曲線，計算自高點的最大跌幅。

    Args:
        returns: 期間報酬率序列

    Returns:
        最大回撤（正數百分比，例如 12.5 表示最大下跌 12.5%）；
        無資料時回傳 0.0
    """
    r = pd.Series(returns, dtype="float64")
    if len(r) == 0:
        return 0.0
    # 由報酬率累積成權益曲線（起始 1.0）
    equity = (1.0 + r).cumprod()
    running_peak = equity.cummax()
    drawdown = (running_peak - equity) / running_peak
    return float(drawdown.max() * 100)
