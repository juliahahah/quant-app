#!/usr/bin/env python3
"""
LLM 智慧分析模組
四個層級的 LLM 加值：數據層(情緒)、因子層(權重)、策略層(regime)、執行層(風控)
"""

import json
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class LLMAnalyst:
    """用 LLM 為量化交易加值的分析器"""

    def __init__(self, ollama_url: str = "http://140.113.179.230:11434",
                 model: str = "glm-4.7-flash",
                 searxng_url: str = "http://localhost:8888"):
        self.ollama_url = ollama_url
        self.model = model
        self.searxng_url = searxng_url

    def _ask_llm(self, prompt: str, temperature: float = 0.3) -> str:
        """呼叫 Ollama LLM"""
        resp = requests.post(
            f"{self.ollama_url}/api/generate",
            json={"model": self.model, "prompt": prompt, "stream": False,
                  "options": {"temperature": temperature}},
            timeout=120
        )
        return resp.json().get("response", "")

    def _search_news(self, query: str, max_results: int = 5) -> List[Dict]:
        """透過 SearXNG 搜尋新聞"""
        try:
            resp = requests.get(
                f"{self.searxng_url}/search",
                params={"q": query, "format": "json", "categories": "news",
                        "language": "zh-TW", "time_range": "week"},
                timeout=10
            )
            results = resp.json().get("results", [])[:max_results]
            return [{"title": r.get("title", ""), "content": r.get("content", ""),
                     "url": r.get("url", "")} for r in results]
        except Exception:
            return []

    # ================================================================
    # Layer 1: 數據層 — 新聞情緒分析
    # ================================================================

    def sentiment_score(self, stock_id: str, stock_name: str) -> Dict:
        """
        搜尋該股票的近期新聞，用 LLM 解讀情緒

        Returns:
            {score: -1.0~1.0, summary: str, news_count: int, signals: [str]}
        """
        # 搜尋新聞
        news = self._search_news(f"{stock_name} {stock_id} 股票")
        if not news:
            return {"score": 0.0, "summary": "無法取得新聞", "news_count": 0, "signals": []}

        news_text = "\n".join([f"- {n['title']}: {n['content'][:150]}" for n in news])

        prompt = f"""你是專業的金融情緒分析師。分析以下關於 {stock_name}({stock_id}) 的新聞，給出情緒評分。

新聞：
{news_text}

請用 JSON 格式回覆（不要其他文字）：
{{
  "score": (浮點數 -1.0 到 1.0，-1=極度看空，0=中性，1=極度看多),
  "summary": "(一句話總結市場情緒)",
  "signals": ["(列出 1-3 個關鍵訊號，例如：法人看多、營收創新高、地緣風險等)"]
}}"""

        try:
            response = self._ask_llm(prompt)
            # 嘗試從回覆中提取 JSON
            result = self._extract_json(response)
            result["news_count"] = len(news)
            result["score"] = max(-1.0, min(1.0, float(result.get("score", 0))))
            return result
        except Exception:
            return {"score": 0.0, "summary": "分析失敗", "news_count": len(news), "signals": []}

    # ================================================================
    # Layer 2: 因子層 — 動態因子權重
    # ================================================================

    def dynamic_factor_weights(self, stock_data: Dict) -> Dict[str, float]:
        """
        根據股票的當前狀態，讓 LLM 決定各因子的權重

        Args:
            stock_data: {rsi, macd_hist, change_pct, net_foreign, per, volume_ratio}

        Returns:
            {rsi: 0.0~1.0, macd: 0.0~1.0, foreign: 0.0~1.0, valuation: 0.0~1.0}
        """
        prompt = f"""你是量化策略分析師。根據以下股票數據，動態分配四個因子的權重。

當前數據：
- RSI(14): {stock_data.get('rsi', 'N/A')}
- MACD Histogram: {stock_data.get('macd_hist', 'N/A')}
- 今日漲跌: {stock_data.get('change_pct', 'N/A')}%
- 外資淨買超: {stock_data.get('net_foreign', 'N/A')} 張
- PER: {stock_data.get('per', 'N/A')}

規則：
- 如果 RSI 極端（>80 或 <20），提高 RSI 權重
- 如果外資大量買賣，提高 foreign 權重
- 如果 PER 極端（>40 或 <8），提高 valuation 權重
- 四個權重加總 = 1.0

請用 JSON 格式回覆（不要其他文字）：
{{"rsi": 0.xx, "macd": 0.xx, "foreign": 0.xx, "valuation": 0.xx}}"""

        try:
            response = self._ask_llm(prompt)
            weights = self._extract_json(response)
            # 確保權重合理
            total = sum(float(v) for v in weights.values())
            if total > 0:
                return {k: round(float(v) / total, 2) for k, v in weights.items()}
        except Exception:
            pass

        # 預設等權重
        return {"rsi": 0.25, "macd": 0.25, "foreign": 0.25, "valuation": 0.25}

    # ================================================================
    # Layer 3: 策略層 — 市場 Regime 判斷
    # ================================================================

    def detect_regime(self, market_data: Dict) -> Dict:
        """
        讓 LLM 判斷目前是趨勢市還是震盪市，建議使用哪種策略

        Args:
            market_data: {index_change_5d, index_change_20d, vix_like, breadth}

        Returns:
            {regime: 'trending'|'ranging'|'volatile', confidence: float,
             recommended_strategy: str, reason: str}
        """
        prompt = f"""你是市場結構分析師。根據以下台股大盤數據，判斷目前的市場狀態。

大盤數據：
- 5 日漲跌幅: {market_data.get('index_change_5d', 'N/A')}%
- 20 日漲跌幅: {market_data.get('index_change_20d', 'N/A')}%
- 市場波動度: {market_data.get('volatility', 'N/A')}
- 上漲家數比例: {market_data.get('breadth', 'N/A')}%

請判斷市場狀態並建議策略。用 JSON 格式回覆（不要其他文字）：
{{
  "regime": "(trending / ranging / volatile 三選一)",
  "confidence": (0.0~1.0),
  "recommended_strategy": "(momentum / oversold / value / foreign 四選一)",
  "reason": "(一句話說明為什麼)"
}}"""

        try:
            response = self._ask_llm(prompt)
            result = self._extract_json(response)
            result["confidence"] = max(0.0, min(1.0, float(result.get("confidence", 0.5))))
            return result
        except Exception:
            return {"regime": "unknown", "confidence": 0.0,
                    "recommended_strategy": "momentum", "reason": "分析失敗，使用預設策略"}

    # ================================================================
    # Layer 4: 執行層 — 即時風控
    # ================================================================

    def risk_check(self, stock_id: str, stock_name: str, action: str) -> Dict:
        """
        在執行交易訊號前，讓 LLM 檢查是否有突發風險

        Args:
            stock_id: 股票代碼
            stock_name: 股票名稱
            action: 'buy' 或 'sell'

        Returns:
            {safe: bool, risk_level: 'low'|'medium'|'high', reason: str, proceed: bool}
        """
        news = self._search_news(f"{stock_name} 風險 OR 警示 OR 下市 OR 違約")

        if not news:
            return {"safe": True, "risk_level": "low",
                    "reason": "未發現重大風險新聞", "proceed": True}

        news_text = "\n".join([f"- {n['title']}" for n in news])

        prompt = f"""你是風控分析師。我準備對 {stock_name}({stock_id}) 執行「{action}」操作。
請檢查以下新聞是否有阻止交易的理由。

相關新聞：
{news_text}

請用 JSON 格式回覆（不要其他文字）：
{{
  "safe": (true/false),
  "risk_level": "(low / medium / high)",
  "reason": "(一句話說明)",
  "proceed": (true=建議執行 / false=建議暫停)
}}"""

        try:
            response = self._ask_llm(prompt)
            return self._extract_json(response)
        except Exception:
            return {"safe": True, "risk_level": "unknown",
                    "reason": "風控分析失敗，預設通過", "proceed": True}

    # ================================================================
    # 整合：完整分析報告
    # ================================================================

    def full_analysis(self, stock_id: str, stock_name: str,
                      stock_data: Dict, market_data: Optional[Dict] = None) -> Dict:
        """
        四層完整分析

        Returns:
            {sentiment, factor_weights, regime, risk, recommendation}
        """
        # Layer 1: 情緒
        sentiment = self.sentiment_score(stock_id, stock_name)

        # Layer 2: 因子權重
        weights = self.dynamic_factor_weights(stock_data)

        # Layer 3: Regime（如果有大盤資料）
        regime = None
        if market_data:
            regime = self.detect_regime(market_data)

        # Layer 4: 風控
        action = "buy" if sentiment["score"] > 0.2 else "sell" if sentiment["score"] < -0.2 else "hold"
        risk = self.risk_check(stock_id, stock_name, action)

        # 綜合建議
        recommendation = self._synthesize(sentiment, weights, regime, risk, stock_data)

        return {
            "stock_id": stock_id,
            "stock_name": stock_name,
            "sentiment": sentiment,
            "factor_weights": weights,
            "regime": regime,
            "risk": risk,
            "recommendation": recommendation,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    def _synthesize(self, sentiment: Dict, weights: Dict,
                    regime: Optional[Dict], risk: Dict, stock_data: Dict) -> Dict:
        """綜合四層結果，產出最終建議"""
        score = 0.0

        # 情緒分數（權重 30%）
        score += sentiment.get("score", 0) * 30

        # 技術面加權分數（權重 40%）
        rsi = stock_data.get("rsi", 50)
        if rsi and 40 < rsi < 60:
            tech_score = 0.5  # 中性
        elif rsi and rsi < 30:
            tech_score = 0.8  # 超賣=機會
        elif rsi and rsi > 70:
            tech_score = -0.3  # 超買=風險
        else:
            tech_score = 0
        score += tech_score * 40 * weights.get("rsi", 0.25)

        macd_hist = stock_data.get("macd_hist", 0)
        if macd_hist and macd_hist > 0:
            score += 20 * weights.get("macd", 0.25)
        elif macd_hist and macd_hist < 0:
            score -= 10 * weights.get("macd", 0.25)

        # 外資（權重 20%）
        net_f = stock_data.get("net_foreign", 0)
        if net_f and net_f > 0:
            score += 15 * weights.get("foreign", 0.25)
        elif net_f and net_f < 0:
            score -= 10 * weights.get("foreign", 0.25)

        # 風控調整（權重 10%）
        if not risk.get("proceed", True):
            score -= 30  # 風控不通過大幅扣分

        # 產出建議
        if score > 20:
            action = "買入"
            strength = "強" if score > 40 else "中"
        elif score < -10:
            action = "賣出"
            strength = "強" if score < -30 else "中"
        else:
            action = "觀望"
            strength = ""

        return {
            "action": action,
            "strength": strength,
            "composite_score": round(score, 1),
            "risk_approved": risk.get("proceed", True),
        }

    def format_report(self, analysis: Dict) -> str:
        """格式化成可讀報告"""
        s = analysis["sentiment"]
        w = analysis["factor_weights"]
        r = analysis.get("regime") or {}
        k = analysis["risk"]
        rec = analysis["recommendation"]

        sentiment_emoji = "🟢" if s["score"] > 0.2 else "🔴" if s["score"] < -0.2 else "🟡"
        risk_emoji = "✅" if k.get("proceed") else "⛔"

        lines = [
            f"📊 {analysis['stock_name']}({analysis['stock_id']}) LLM 深度分析",
            f"時間：{analysis['timestamp']}",
            "=" * 50,
            "",
            f"【Layer 1 情緒面】{sentiment_emoji} {s['score']:+.2f}",
            f"  {s.get('summary', '')}",
            f"  新聞數：{s.get('news_count', 0)} 篇",
        ]
        if s.get("signals"):
            lines.append(f"  訊號：{'、'.join(s['signals'])}")

        lines += [
            "",
            f"【Layer 2 因子權重】",
            f"  RSI:{w.get('rsi',0):.0%} | MACD:{w.get('macd',0):.0%} | "
            f"外資:{w.get('foreign',0):.0%} | 估值:{w.get('valuation',0):.0%}",
        ]

        if r:
            regime_map = {"trending": "趨勢市", "ranging": "震盪市", "volatile": "高波動"}
            lines += [
                "",
                f"【Layer 3 市場狀態】{regime_map.get(r.get('regime'), r.get('regime', 'N/A'))}",
                f"  信心度：{r.get('confidence', 0):.0%}",
                f"  建議策略：{r.get('recommended_strategy', 'N/A')}",
                f"  原因：{r.get('reason', '')}",
            ]

        lines += [
            "",
            f"【Layer 4 風控】{risk_emoji} {k.get('risk_level', 'N/A')}",
            f"  {k.get('reason', '')}",
            "",
            "=" * 50,
            f"📌 綜合建議：{rec['action']}"
            + (f"（{rec['strength']}）" if rec["strength"] else ""),
            f"   綜合評分：{rec['composite_score']:+.1f}",
            f"   風控通過：{'是' if rec['risk_approved'] else '否 ⚠️'}",
        ]

        return "\n".join(lines)

    def _extract_json(self, text: str) -> Dict:
        """從 LLM 回覆中提取 JSON"""
        # 嘗試直接 parse
        text = text.strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # 嘗試找 ```json ... ``` 區塊
        if "```json" in text:
            start = text.index("```json") + 7
            end = text.index("```", start)
            return json.loads(text[start:end].strip())

        # 嘗試找 { ... }
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])

        raise ValueError(f"Cannot extract JSON from: {text[:200]}")


def main():
    import argparse
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
    parser = argparse.ArgumentParser(description='LLM 智慧股票分析')
    parser.add_argument('stock_id', help='股票代碼（如 2330）')
    parser.add_argument('stock_name', help='股票名稱（如 台積電）')
    parser.add_argument('--model', default='glm-4.7-flash', help='LLM 模型')
    args = parser.parse_args()

    # 先用 screener 拿基本數據
    from src.screener import StockScreener
    screener = StockScreener()
    stock_data = screener._analyze_stock(args.stock_id, args.stock_name)

    if not stock_data:
        print(f"無法取得 {args.stock_id} 的數據")
        return

    analyst = LLMAnalyst(model=args.model)
    analysis = analyst.full_analysis(args.stock_id, args.stock_name, stock_data)
    print(analyst.format_report(analysis))


if __name__ == '__main__':
    main()
