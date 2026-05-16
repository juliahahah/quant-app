# quant-app

量化交易應用程式，包含即時股價抓取、技術指標計算、回測引擎和 Telegram 通知功能。

## 專案結構

```
quant-app/
├── src/
│   ├── __init__.py
│   └── fetch_stock_price.py  # 即時股價抓取
├── tests/
│   └── test_fetch_stock_price.py
├── requirements.txt
├── feature_list.json
├── progress.md
├── quality-document.md
└── README.md
```

## 安裝

```bash
cd ~/projects/quant-app
pip install -r requirements.txt
```

## 使用

### 即時股價抓取

```bash
python src/fetch_stock_price.py AAPL
python src/fetch_stock_price.py TSLA --format json
```

## 功能清單

- [x] 即時股價抓取
- [ ] 技術指標計算（MA, RSI, MACD）
- [ ] 回測引擎
- [ ] 策略訊號通知（透過 Telegram）

## 開發規則

- 每次只實作一個 feature
- 完成後要跑 verification 確認
- 通過後才能移動到下一個 feature