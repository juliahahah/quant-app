import pytest
import pandas as pd
import numpy as np
from src.indicators import TechnicalIndicators


def test_sma():
    data = [1, 2, 3, 4, 5]
    period = 3
    sma = TechnicalIndicators.sma(data, period)
    expected = pd.Series([np.nan, np.nan, 2.0, 3.0, 4.0])
    pd.testing.assert_series_equal(sma, expected)


def test_ema():
    data = [1, 2, 3, 4, 5]
    period = 2
    ema = TechnicalIndicators.ema(data, period)
    expected = pd.Series([1.0, 1.6666666666666667, 2.5555555555555554, 3.5185185185185186, 4.506172839506173])
    pd.testing.assert_series_equal(ema, expected)


def test_rsi():
    data = [10, 12, 10, 12, 10, 12]
    period = 2
    rsi = TechnicalIndicators.rsi(data, period)
    expected = pd.Series([np.nan, 100.0, 50.0, 50.0, 50.0, 50.0])
    pd.testing.assert_series_equal(rsi, expected)


def test_macd():
    data = [5] * 10
    fast_period = 2
    slow_period = 3
    signal_period = 1
    macd_line, signal_line, histogram = TechnicalIndicators.macd(data, fast_period, slow_period, signal_period)
    
    # Drop NaN values and check if remaining are zero
    macd_valid = macd_line.dropna()
    signal_valid = signal_line.dropna()
    hist_valid = histogram.dropna()
    
    assert all(macd_valid == 0)
    assert all(signal_valid == 0)
    assert all(hist_valid == 0)