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


def test_bollinger_bands():
    # 固定值序列：標準差為 0，三軌應重合於該值
    data = [10, 10, 10, 10, 10]
    upper, middle, lower = TechnicalIndicators.bollinger_bands(data, period=3, num_std=2.0)
    assert middle.dropna().tolist() == [10.0, 10.0, 10.0]
    assert upper.dropna().tolist() == [10.0, 10.0, 10.0]
    assert lower.dropna().tolist() == [10.0, 10.0, 10.0]

    # 上軌應 >= 中軌 >= 下軌
    data2 = [1, 2, 3, 4, 5, 6]
    u, m, l = TechnicalIndicators.bollinger_bands(data2, period=3, num_std=2.0)
    valid = u.notna()
    assert all(u[valid] >= m[valid])
    assert all(m[valid] >= l[valid])
    # period=3、最後一窗 [4,5,6]：中軌=5，母體標準差=sqrt(2/3)
    expected_std = np.sqrt(2.0 / 3.0)
    assert m.iloc[-1] == pytest.approx(5.0)
    assert u.iloc[-1] == pytest.approx(5.0 + 2.0 * expected_std)
    assert l.iloc[-1] == pytest.approx(5.0 - 2.0 * expected_std)


def test_stochastic():
    high = [10, 11, 12, 13, 14]
    low = [5, 6, 7, 8, 9]
    close = [7, 9, 11, 13, 9]
    percent_k, percent_d = TechnicalIndicators.stochastic(high, low, close, k_period=3, d_period=2)

    # 第 3 點（index 2）：區間 high=12, low=5, close=11 → (11-5)/(12-5)*100
    assert percent_k.iloc[2] == pytest.approx((11 - 5) / (12 - 5) * 100)
    # 收盤等於區間最高 → %K = 100（index 3：high區間[11,12,13]=13, low[6,7,8]=6, close=13）
    assert percent_k.iloc[3] == pytest.approx((13 - 6) / (13 - 6) * 100)
    # %K 應落在 0~100
    valid = percent_k.dropna()
    assert all((valid >= 0) & (valid <= 100))
    # %D 是 %K 的移動平均，長度一致
    assert len(percent_d) == len(close)


def test_stochastic_flat_range():
    # 區間最高 == 最低時不應除以零，定義為 0
    high = [5, 5, 5]
    low = [5, 5, 5]
    close = [5, 5, 5]
    percent_k, _ = TechnicalIndicators.stochastic(high, low, close, k_period=2, d_period=2)
    assert percent_k.iloc[-1] == 0.0


def test_atr():
    high = [10, 11, 12, 13]
    low = [8, 9, 10, 11]
    close = [9, 10, 11, 12]
    atr = TechnicalIndicators.atr(high, low, close, period=2)

    # 各日 TR：
    # i0: 高低差=2（無昨收）
    # i1: max(11-9, |11-9|, |9-9|)=2
    # i2: max(12-10, |12-10|, |10-10|)=2
    # i3: max(13-11, |13-11|, |11-11|)=2
    # period=2 的移動平均皆為 2
    assert atr.dropna().tolist() == pytest.approx([2.0, 2.0, 2.0])
    # 前 period-1 個應為 NaN
    assert pd.isna(atr.iloc[0])