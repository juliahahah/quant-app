#!/usr/bin/env python3
"""
台股選股掃描器
整合 FinMind 即時數據 + 技術指標，批次掃描並排序
"""

import warnings
warnings.filterwarnings('ignore')

from FinMind.data import DataLoader
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from src.indicators import TechnicalIndicators
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging

# 抑制 FinMind 的 INFO log
logging.getLogger('FinMind').setLevel(logging.WARNING)

# 預設掃描的台股清單（權值股 + 熱門 ETF）
DEFAULT_STOCKS = {
    '2330': '台積電', '2454': '聯發科', '2317': '鴻海',
    '2303': '聯電',   '2308': '台達電', '2382': '廣達',
    '2886': '兆豐金', '2412': '中華電', '1301': '台塑',
    '2002': '中鋼',   '3008': '大立光',
    '0050': '元大50', '0056': '元大高股息', '00878': '國泰永續高股息',
}


class StockScreener:
    """台股選股掃描器"""

    def __init__(self, token: Optional[str] = None):
        self.dl = DataLoader()
        if token:
            self.dl.login_by_token(api_token=token)
        self.start_date = (datetime.now() - timedelta(days=60)).strftime('%Y-%m-%d')
        self.chip_start = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')

    def scan(self, stock_ids: Optional[Dict[str, str]] = None, strategy: str = 'momentum') -> List[Dict]:
        """
        掃描股票並依策略排序

        Args:
            stock_ids: {代碼: 名稱} dict，None 則用預設清單
            strategy: 'momentum'(動能) | 'oversold'(超賣反彈) | 'value'(價值) | 'foreign'(外資跟單)

        Returns:
            排序後的股票列表
        """
        stocks = stock_ids or DEFAULT_STOCKS
        results = []

        for sid, name in stocks.items():
            try:
                info = self._analyze_stock(sid, name)
                if info:
                    info['score'] = self._calc_score(info, strategy)
                    results.append(info)
            except Exception:
                continue

        # 按 score 降序排序
        results.sort(key=lambda x: x['score'], reverse=True)
        return results

    def _analyze_stock(self, stock_id: str, name: str) -> Optional[Dict]:
        """分析單一股票"""
        # 1. 股價
        price = self.dl.taiwan_stock_daily(stock_id=stock_id, start_date=self.start_date)
        if price.empty or len(price) < 20:
            return None

        closes = price['close'].tolist()
        latest = price.iloc[-1]
        prev = price.iloc[-2]
        chg_pct = (latest['close'] - prev['close']) / prev['close'] * 100

        # 2. 技術指標
        rsi = TechnicalIndicators.rsi(closes, 14).iloc[-1]
        macd_line, signal, hist = TechnicalIndicators.macd(closes)
        sma_20 = TechnicalIndicators.sma(closes, 20).iloc[-1]

        # 3. 外資買賣超
        net_foreign = 0
        try:
            chip = self.dl.taiwan_stock_institutional_investors(
                stock_id=stock_id, start_date=self.chip_start
            )
            foreign = chip[chip['name'] == 'Foreign_Investor']
            if not foreign.empty:
                last = foreign.iloc[-1]
                net_foreign = int(last['buy']) - int(last['sell'])
        except Exception:
            pass

        # 4. PER
        per = None
        try:
            per_data = self.dl.taiwan_stock_per_pbr(
                stock_id=stock_id, start_date=self.chip_start
            )
            if not per_data.empty:
                per_val = per_data.iloc[-1]['PER']
                per = float(per_val) if per_val and str(per_val) != '-' else None
        except Exception:
            pass

        return {
            'stock_id': stock_id,
            'name': name,
            'close': latest['close'],
            'change_pct': round(chg_pct, 2),
            'rsi': round(rsi, 1) if not (rsi != rsi) else None,  # NaN check
            'macd_hist': round(hist.iloc[-1], 4) if not (hist.iloc[-1] != hist.iloc[-1]) else 0,
            'above_sma20': latest['close'] > sma_20 if not (sma_20 != sma_20) else False,
            'net_foreign': net_foreign,
            'per': per,
            'date': latest['date'],
        }

    def _calc_score(self, info: Dict, strategy: str) -> float:
        """根據策略計算評分"""
        score = 0.0
        rsi = info.get('rsi') or 50
        hist = info.get('macd_hist') or 0
        net_f = info.get('net_foreign') or 0
        per = info.get('per')

        if strategy == 'momentum':
            # 動能選股：RSI 適中偏強 + MACD 多頭 + 外資買 + 站上 SMA20
            if 50 < rsi < 75:
                score += 30
            if hist > 0:
                score += 25
            if net_f > 0:
                score += 25 + min(net_f / 1_000_000, 20)  # 外資買越多加越多，上限 20
            if info.get('above_sma20'):
                score += 20

        elif strategy == 'oversold':
            # 超賣反彈：RSI 低 + MACD 翻正 + 外資沒有大賣
            if rsi < 30:
                score += 40
            elif rsi < 40:
                score += 25
            if hist > 0:
                score += 30
            if net_f > -1_000_000:
                score += 15
            if per and per < 15:
                score += 15

        elif strategy == 'value':
            # 價值選股：低 PER + 外資買 + RSI 不超買
            if per:
                if per < 12:
                    score += 35
                elif per < 18:
                    score += 20
            if net_f > 0:
                score += 25
            if rsi < 65:
                score += 20
            if info.get('above_sma20'):
                score += 20

        elif strategy == 'foreign':
            # 外資跟單：純看外資淨買超排序
            score = net_f / 1000  # 轉換成千張

        return round(score, 2)

    def format_report(self, results: List[Dict], strategy: str, top_n: int = 5) -> str:
        """格式化成可讀報告"""
        strategy_names = {
            'momentum': '🚀 動能選股',
            'oversold': '📉 超賣反彈',
            'value': '💰 價值選股',
            'foreign': '🏦 外資跟單',
        }

        lines = [
            f"{strategy_names.get(strategy, strategy)} 掃描結果",
            f"日期：{results[0]['date'] if results else 'N/A'}",
            f"掃描標的：{len(results)} 支",
            "=" * 50,
            "",
        ]

        for i, r in enumerate(results[:top_n]):
            rsi_str = f"{r['rsi']:.0f}" if r['rsi'] else 'N/A'
            per_str = f"{r['per']:.1f}" if r['per'] else 'N/A'
            foreign_str = f"{r['net_foreign']/1000:+,.0f}K張" if r['net_foreign'] else 'N/A'
            macd_str = '多' if r['macd_hist'] > 0 else '空'
            sma_str = '站上' if r['above_sma20'] else '跌破'

            lines.append(f"#{i+1} {r['stock_id']} {r['name']}")
            lines.append(f"   收盤 {r['close']:.0f} ({r['change_pct']:+.1f}%)")
            lines.append(f"   RSI:{rsi_str} | MACD:{macd_str} | MA20:{sma_str}")
            lines.append(f"   外資:{foreign_str} | PER:{per_str}")
            lines.append(f"   評分:{r['score']:.0f}")
            lines.append("")

        return "\n".join(lines)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='台股選股掃描器')
    parser.add_argument('--strategy', '-s', choices=['momentum', 'oversold', 'value', 'foreign'],
                        default='momentum', help='選股策略')
    parser.add_argument('--top', '-n', type=int, default=5, help='顯示前 N 名')
    args = parser.parse_args()

    screener = StockScreener()
    results = screener.scan(strategy=args.strategy)
    report = screener.format_report(results, args.strategy, args.top)
    print(report)


if __name__ == '__main__':
    main()
