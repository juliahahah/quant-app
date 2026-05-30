#!/usr/bin/env python3
"""測試 LLM 分析模組的核心邏輯（不呼叫外部 API）"""

import unittest
from unittest.mock import patch, MagicMock
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.llm_analyst import LLMAnalyst


class TestLLMAnalyst(unittest.TestCase):

    def setUp(self):
        self.analyst = LLMAnalyst()

    def test_extract_json_direct(self):
        """直接 JSON 字串"""
        result = self.analyst._extract_json('{"score": 0.5, "summary": "ok"}')
        self.assertEqual(result["score"], 0.5)

    def test_extract_json_with_markdown(self):
        """包在 markdown code block 裡的 JSON"""
        text = 'Here is the result:\n```json\n{"score": -0.3}\n```'
        result = self.analyst._extract_json(text)
        self.assertEqual(result["score"], -0.3)

    def test_extract_json_with_surrounding_text(self):
        """前後有文字的 JSON"""
        text = 'The analysis shows {"regime": "trending", "confidence": 0.8} based on data.'
        result = self.analyst._extract_json(text)
        self.assertEqual(result["regime"], "trending")

    def test_synthesize_bullish(self):
        """看多情境：正面情緒 + RSI 適中 + MACD 多頭 + 外資買 + 風控通過"""
        sentiment = {"score": 0.7}
        weights = {"rsi": 0.25, "macd": 0.25, "foreign": 0.25, "valuation": 0.25}
        risk = {"proceed": True}
        stock_data = {"rsi": 55, "macd_hist": 0.5, "net_foreign": 1000000}

        rec = self.analyst._synthesize(sentiment, weights, None, risk, stock_data)
        self.assertEqual(rec["action"], "買入")
        self.assertGreater(rec["composite_score"], 20)

    def test_synthesize_risk_blocked(self):
        """風控阻擋：即使情緒看多，風控不通過也拉低分數"""
        sentiment = {"score": 0.8}
        weights = {"rsi": 0.25, "macd": 0.25, "foreign": 0.25, "valuation": 0.25}
        risk = {"proceed": False}
        stock_data = {"rsi": 55, "macd_hist": 0.5, "net_foreign": 1000000}

        rec = self.analyst._synthesize(sentiment, weights, None, risk, stock_data)
        self.assertFalse(rec["risk_approved"])

    def test_synthesize_bearish(self):
        """看空情境：負面情緒 + RSI 超買 + MACD 空頭 + 外資賣"""
        sentiment = {"score": -0.6}
        weights = {"rsi": 0.25, "macd": 0.25, "foreign": 0.25, "valuation": 0.25}
        risk = {"proceed": True}
        stock_data = {"rsi": 82, "macd_hist": -0.3, "net_foreign": -5000000}

        rec = self.analyst._synthesize(sentiment, weights, None, risk, stock_data)
        self.assertEqual(rec["action"], "賣出")
        self.assertLess(rec["composite_score"], -10)


if __name__ == '__main__':
    unittest.main()
