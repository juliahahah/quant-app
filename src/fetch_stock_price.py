#!/usr/bin/env python3
"""
即時股價抓取模組
使用 Yahoo Finance API 抓取股票即時價格
"""

import requests
from datetime import datetime
from typing import Optional, Dict, Any


class StockPriceFetcher:
    """股票價格抓取器"""

    BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart"

    def __init__(self):
        self.session = requests.Session()

    def fetch_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        抓取股票即時價格

        Args:
            symbol: 股票代碼（如 AAPL, TSLA, MSFT）

        Returns:
            包含股價資訊的字典，失敗返回 None
        """
        try:
            url = f"{self.BASE_URL}/{symbol}?interval=1d&range=1d"
            response = self.session.get(url, timeout=10)

            if response.status_code != 200:
                print(f"❌ HTTP {response.status_code}: {response.reason}")
                return None

            data = response.json()

            # 解析價格資訊
            result = self._parse_price_data(symbol, data)
            return result

        except requests.exceptions.Timeout:
            print("❌ 請求逾時，請稍後再試")
        except requests.exceptions.RequestException as e:
            print(f"❌ 網路錯誤: {e}")
        except KeyError as e:
            print(f"❌ 資料格式錯誤: {e}")
        except Exception as e:
            print(f"❌ 未知錯誤: {e}")

        return None

    def _parse_price_data(self, symbol: str, data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """解析 Yahoo Finance 回傳的價格資料"""

        # 檢查是否有錯誤
        if "error" in data:
            print(f"❌ API 錯誤: {data['error'].get('description', 'Unknown error')}")
            return None

        # 獲取指標資訊
        meta = data.get("meta", {})
        chart = data.get("chart", {})
        result = chart.get("result", [])

        if not result:
            print(f"❌ 未找到 {symbol} 的資料")
            return None

        result = result[0]

        # 獲取最新價格
        timestamp = result.get("timestamp", [0])[-1]
        quote = result.get("indicators", {}).get("quote", [{}])[0]
        adjclose = result.get("indicators", {}).get("adjclose", [{}])[0]

        # 檢查是否有價格資料
        if not quote.get("close"):
            print(f"❌ {symbol} 目前無價格資訊")
            return None

        close = quote["close"][-1]
        high = quote["high"][-1]
        low = quote["low"][-1]
        volume = quote["volume"][-1] if quote["volume"] else 0
        prev_close = adjclose["adjclose"][-1] if adjclose.get("adjclose") else None

        # 格式化時間
        dt = datetime.fromtimestamp(timestamp)

        # 計算漲跌
        change = close - prev_close if prev_close else 0
        change_pct = (change / prev_close * 100) if prev_close else 0

        return {
            "symbol": symbol.upper(),
            "name": meta.get("shortName", symbol.upper()),
            "price": round(close, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "volume": volume,
            "prev_close": round(prev_close, 2) if prev_close else None,
            "change": round(change, 2),
            "change_pct": round(change_pct, 2),
            "datetime": dt.strftime("%Y-%m-%d %H:%M:%S"),
        }

    def format_output(self, data: Dict[str, Any]) -> str:
        """格式化輸出"""
        symbol = data["symbol"]
        price = data["price"]
        change = data["change"]
        change_pct = data["change_pct"]
        high = data["high"]
        low = data["low"]
        volume = data["volume"]
        prev_close = data["prev_close"]
        dt = data["datetime"]

        # 漲跌標記
        arrow = "🟢" if change >= 0 else "🔴"
        trend = "📈" if change_pct >= 0 else "📉"

        lines = [
            f"📊 股票資訊: {symbol} ({data['name']})",
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━",
            f"當前價格: {price:,.2f} {trend}",
            f"──────────────────────────────────────",
            f"最高: {high:,.2f}  |  最低: {low:,.2f}",
            f"成交量: {volume:,}",
            f"──────────────────────────────────────",
            f"前收: {prev_close:,.2f}" if prev_close else "",
            f"漲跌: {arrow} {change:+,.2f} ({change_pct:+.2f}%)",
            f"──────────────────────────────────────",
            f"更新時間: {dt}",
        ]

        return "\n".join(lines)


def main():
    """主程式"""
    import argparse

    parser = argparse.ArgumentParser(description="抓取股票即時價格")
    parser.add_argument("symbol", help="股票代碼（如 AAPL, TSLA）")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="輸出格式")

    args = parser.parse_args()

    fetcher = StockPriceFetcher()
    data = fetcher.fetch_price(args.symbol)

    if data:
        if args.format == "json":
            import json
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print(fetcher.format_output(data))
    else:
        exit(1)


if __name__ == "__main__":
    main()