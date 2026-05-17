import pytest
import pandas as pd
from src.backtester import Backtester


def test_ma_crossover_strategy():
    dates = pd.date_range(start='2023-01-01', end='2023-01-10')
    prices = [100, 101, 102, 101, 100, 101, 102, 103, 102, 101]
    data = pd.DataFrame({'date': dates, 'close': prices})
    
    backtester = Backtester(data, initial_capital=10000.0)
    backtester.apply_strategy('ma_crossover', short_window=2, long_window=3)
    
    assert len(backtester.trades) == 2
    assert backtester.trades[0]['type'] == 'buy'
    assert backtester.trades[0]['price'] == 102
    assert backtester.trades[1]['type'] == 'sell'
    assert backtester.trades[1]['price'] == 101


def test_no_trades():
    dates = pd.date_range(start='2023-01-01', periods=5)
    prices = [100] * 5
    data = pd.DataFrame({'date': dates, 'close': prices})
    
    backtester = Backtester(data, initial_capital=10000.0)
    backtester.apply_strategy('ma_crossover', short_window=2, long_window=3)
    
    assert len(backtester.trades) == 0


def test_equity_curve():
    dates = pd.date_range(start='2023-01-01', periods=3)
    prices = [100, 101, 102]
    data = pd.DataFrame({'date': dates, 'close': prices})
    
    backtester = Backtester(data, initial_capital=10000.0)
    backtester.apply_strategy('ma_crossover', short_window=2, long_window=3)
    
    # Since no trades are executed in this scenario (due to SMA windows), equity should remain constant
    assert backtester.equity_curve == [10000.0, 10000.0, 10000.0]