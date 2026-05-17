#!/usr/bin/env python3
"""
回測引擎模組
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any
from src.indicators import TechnicalIndicators


class Backtester:
    """回測引擎核心類"""

    def __init__(self, data: pd.DataFrame, initial_capital: float = 10000.0):
        self.data = data
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.position = 0  # 0: no position, 1: long position
        self.trades = []
        self.equity_curve = []

    def apply_strategy(self, strategy_name: str, **params):
        """應用策略"""
        if strategy_name == "ma_crossover":
            short_window = params.get("short_window", 10)
            long_window = params.get("long_window", 50)
            self._ma_crossover_strategy(short_window, long_window)
        else:
            raise ValueError(f"未知策略: {strategy_name}")

    def _ma_crossover_strategy(self, short_window: int, long_window: int):
        """簡單移動平均線交叉策略"""
        # 計算SMA
        sma_short = TechnicalIndicators.sma(self.data["close"].tolist(), short_window)
        sma_long = TechnicalIndicators.sma(self.data["close"].tolist(), long_window)

        # 合併到dataframe
        self.data["sma_short"] = sma_short
        self.data["sma_long"] = sma_long

        # 生成交易信號
        self.data["signal"] = 0
        # 短線SMA上穿長線SMA時買入
        self.data.loc[(self.data["sma_short"] > self.data["sma_long"]) & 
                     (self.data["sma_short"].shift(1) <= self.data["sma_long"].shift(1)), 
                     "signal"] = 1
        # 短線SMA下穿長線SMA時賣出
        self.data.loc[(self.data["sma_short"] < self.data["sma_long"]) & 
                     (self.data["sma_short"].shift(1) >= self.data["sma_long"].shift(1)), 
                     "signal"] = -1

        # 執行交易
        for i in range(len(self.data)):
            current_signal = self.data.iloc[i]["signal"]
            current_price = self.data.iloc[i]["close"]
            
            if current_signal == 1 and self.position == 0:
                # 买入
                self.position = 1
                self.trades.append({
                    "type": "buy",
                    "price": current_price,
                    "date": self.data.iloc[i]["date"]
                })
            elif current_signal == -1 and self.position == 1:
                # 卖出
                self.position = 0
                self.trades.append({
                    "type": "sell",
                    "price": current_price,
                    "date": self.data.iloc[i]["date"]
                })

        # 計算權益曲線
        self._calculate_equity_curve()

    def _calculate_equity_curve(self):
        """計算每日權益變化"""
        capital = self.initial_capital
        self.equity_curve = [capital]
        
        for i in range(1, len(self.data)):
            current_price = self.data.iloc[i]["close"]
            prev_price = self.data.iloc[i-1]["close"]
            
            if self.position == 1:
                # 持有股票，權益變化基於價格變動
                capital = capital * (current_price / prev_price)
            self.equity_curve.append(capital)

    def get_performance_metrics(self) -> Dict[str, float]:
        """計算回測績效指標"""
        # 總報酬
        total_return = (self.equity_curve[-1] - self.initial_capital) / self.initial_capital * 100
        
        # 最大回撤
        peak = self.equity_curve[0]
        max_drawdown = 0.0
        for value in self.equity_curve:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak * 100
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        # 勝率
        wins = 0
        for i in range(0, len(self.trades), 2):
            if i+1 < len(self.trades):
                buy_price = self.trades[i]["price"]
                sell_price = self.trades[i+1]["price"]
                if sell_price > buy_price:
                    wins += 1
        win_rate = wins / (len(self.trades) // 2) if len(self.trades) > 0 else 0
        
        # 夏普比率（假設無風險利率為0）
        returns = []
        for i in range(1, len(self.equity_curve)):
            returns.append((self.equity_curve[i] - self.equity_curve[i-1]) / self.equity_curve[i-1])
        sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) != 0 else 0
        
        return {
            "total_return": total_return,
            "max_drawdown": max_drawdown,
            "win_rate": win_rate,
            "sharpe_ratio": sharpe_ratio
        }


def main():
    """示例用法"""
    # 生成模擬數據
    dates = pd.date_range(start="2023-01-01", end="2023-01-10")
    prices = [100, 101, 102, 101, 100, 101, 102, 103, 102, 101]
    data = pd.DataFrame({"date": dates, "close": prices})
    
    backtester = Backtester(data, initial_capital=10000.0)
    backtester.apply_strategy("ma_crossover", short_window=2, long_window=3)
    metrics = backtester.get_performance_metrics()
    
    print("绩效报告:")
    print(f"總報酬: {metrics['total_return']:.2f}%")
    print(f"最大回撤: {metrics['max_drawdown']:.2f}%")
    print(f"勝率: {metrics['win_rate']:.2%}")
    print(f"夏普比率: {metrics['sharpe_ratio']:.2f}")


if __name__ == "__main__":
    main()