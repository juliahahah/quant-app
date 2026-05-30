#!/usr/bin/env python3
"""測試選股掃描器的評分邏輯"""

import unittest
from src.screener import StockScreener


class TestScreenerScoring(unittest.TestCase):
    """測試評分邏輯（不呼叫 API）"""

    def setUp(self):
        self.screener = StockScreener.__new__(StockScreener)

    def test_momentum_high_score(self):
        """動能股：RSI 適中 + MACD 多頭 + 外資買 + 站上 MA20"""
        info = {
            'rsi': 65, 'macd_hist': 0.5, 'net_foreign': 5_000_000,
            'above_sma20': True, 'per': 20,
        }
        score = self.screener._calc_score(info, 'momentum')
        self.assertGreater(score, 90)

    def test_momentum_low_score(self):
        """弱勢股：RSI 超買 + MACD 空 + 外資賣"""
        info = {
            'rsi': 85, 'macd_hist': -0.3, 'net_foreign': -2_000_000,
            'above_sma20': False, 'per': 30,
        }
        score = self.screener._calc_score(info, 'momentum')
        self.assertEqual(score, 0)

    def test_oversold_high_score(self):
        """超賣股：RSI < 30 + MACD 翻正"""
        info = {
            'rsi': 25, 'macd_hist': 0.1, 'net_foreign': -500_000,
            'above_sma20': False, 'per': 10,
        }
        score = self.screener._calc_score(info, 'oversold')
        self.assertGreater(score, 80)

    def test_value_low_per(self):
        """價值股：低 PER + 外資買"""
        info = {
            'rsi': 50, 'macd_hist': 0.1, 'net_foreign': 1_000_000,
            'above_sma20': True, 'per': 10,
        }
        score = self.screener._calc_score(info, 'value')
        self.assertGreater(score, 80)

    def test_foreign_score_is_net_buy(self):
        """外資跟單：分數等於淨買超千張"""
        info = {
            'rsi': 50, 'macd_hist': 0, 'net_foreign': 50_000_000,
            'above_sma20': True, 'per': 20,
        }
        score = self.screener._calc_score(info, 'foreign')
        self.assertEqual(score, 50_000)


if __name__ == '__main__':
    unittest.main()
