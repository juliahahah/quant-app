#!/usr/bin/env python3
"""單元測試 - fetch_stock_price"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import sys
import os
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from fetch_stock_price import StockPriceFetcher


class TestStockPriceFetcher(unittest.TestCase):
    """測試 StockPriceFetcher 類別"""

    def setUp(self):
        self.fetcher = StockPriceFetcher()

    @patch("requests.Session.get")
    def test_fetch_price_success(self, mock_get):
        """測試成功抓取股價"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "meta": {
                "shortName": "Apple Inc.",
                "symbol": "AAPL",
                "regularMarketPrice": 175.50,
                "regularMarketDayHigh": 177.00,
                "regularMarketDayLow": 174.20,
                "regularMarketVolume": 50000000,
                "regularMarketPreviousClose": 173.80,
            },
            "chart": {
                "result": [
                    {
                        "timestamp": [1715551200],
                        "indicators": {
                            "quote": [{"close": [175.50], "high": [177.00], "low": [174.20], "volume": [50000000]}],
                            "adjclose": [{"adjclose": [173.80]}],
                        },
                    }
                ]
            },
        }
        mock_get.return_value = mock_response

        result = self.fetcher.fetch_price("AAPL")

        self.assertIsNotNone(result)
        self.assertEqual(result["symbol"], "AAPL")
        self.assertEqual(result["name"], "Apple Inc.")
        self.assertEqual(result["price"], 175.50)

    @patch("requests.Session.get")
    def test_fetch_price_timeout(self, mock_get):
        """測試逾時錯誤"""
        mock_get.side_effect = requests.exceptions.Timeout()

        result = self.fetcher.fetch_price("AAPL")

        self.assertIsNone(result)

    @patch("requests.Session.get")
    def test_fetch_price_network_error(self, mock_get):
        """測試網路錯誤"""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        result = self.fetcher.fetch_price("AAPL")

        self.assertIsNone(result)

    @patch("requests.Session.get")
    def test_fetch_price_invalid_response(self, mock_get):
        """測試無效回應"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        result = self.fetcher.fetch_price("INVALID")

        self.assertIsNone(result)

    @patch("requests.Session.get")
    def test_fetch_price_no_data(self, mock_get):
        """測試無資料"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"error": "Symbol not found"}
        mock_get.return_value = mock_response

        result = self.fetcher.fetch_price("INVALID")

        self.assertIsNone(result)

    @patch("requests.Session.get")
    def test_parse_price_data_valid(self, mock_get):
        """測試解析有效價格資料"""
        data = {
            "meta": {
                "shortName": "Tesla, Inc.",
                "symbol": "TSLA",
                "regularMarketPrice": 210.30,
                "regularMarketDayHigh": 212.50,
                "regularMarketDayLow": 208.90,
                "regularMarketVolume": 30000000,
                "regularMarketPreviousClose": 209.50,
            },
            "chart": {
                "result": [
                    {
                        "timestamp": [1715551200],
                        "indicators": {
                            "quote": [{"close": [210.30], "high": [212.50], "low": [208.90], "volume": [30000000]}],
                            "adjclose": [{"adjclose": [209.50]}],
                        },
                    }
                ]
            },
        }

        result = self.fetcher._parse_price_data("TSLA", data)

        self.assertIsNotNone(result)
        self.assertEqual(result["symbol"], "TSLA")
        self.assertEqual(result["name"], "Tesla, Inc.")
        self.assertEqual(result["price"], 210.30)
        self.assertEqual(result["high"], 212.50)
        self.assertEqual(result["low"], 208.90)

    def test_format_output(self):
        """測試格式化輸出"""
        data = {
            "symbol": "AAPL",
            "name": "Apple Inc.",
            "price": 175.50,
            "high": 177.00,
            "low": 174.20,
            "volume": 50000000,
            "prev_close": 173.80,
            "change": 1.70,
            "change_pct": 0.98,
            "datetime": "2024-05-12 15:00:00",
        }

        output = self.fetcher.format_output(data)

        self.assertIn("AAPL", output)
        self.assertIn("Apple Inc.", output)
        self.assertIn("175.50", output)
        self.assertIn("177.00", output)
        self.assertIn("174.20", output)
        self.assertIn("50,000,000", output)


if __name__ == "__main__":
    unittest.main()