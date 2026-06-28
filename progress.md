# Progress Log

## Current Verified State

- Repository root: /home/julia/projects/quant-app
- Standard startup path: `./init.sh`
- Standard verification path: `python3 -m pytest`
- Baseline verification result: 27 passed (2026-06-28)
- Current highest-priority unfinished feature: feat-007（更多技術指標：Bollinger / KD / ATR）
- Current blocker: none

## Session Log

### Session 001 — State 對齊與 loop 啟動準備

- Date: 2026-06-28
- Goal: 對齊 feature_list.json 到 git 真實進度，建立閉環 loop 的乾淨起點
- Completed:
  - 補上 feat-005（選股掃描器）、feat-006（LLM 智慧分析）為 passing 並補 evidence
  - 補上 feat-004 缺漏的 evidence
  - 新增 feat-007（更多技術指標）為 not_started，作為 loop 的下一個目標
- Verification run: `python3 -m pytest` → 27 passed in 0.56s
- Evidence captured: feature_list.json evidence 欄位、本檔基準
- Commits: （本 session 結束時提交）
- Files or artifacts updated: feature_list.json, progress.md
- Known risk or unresolved issue: feat-007 尚未實作；feat-005/006 部分功能依賴外部服務（FinMind、Ollama 端點），單元測試以 mock 為主
- Next best step: 實作 feat-007 —— 在 src/indicators.py 新增 bollinger_bands / stochastic(KD) / atr，並於 tests/test_indicators.py 補測試，pytest 全綠後標 passing
