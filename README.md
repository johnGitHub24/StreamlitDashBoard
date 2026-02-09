# Streamlit Dashboard 快速上手專案

這是一個專為學習 Streamlit 和 Dashboard 開發而設計的練習專案。

## 📋 專案特色

- ✅ **快速上手**：簡潔的程式碼結構，易於理解
- ✅ **DataFrame 核心**：所有資料處理都基於 pandas DataFrame
- ✅ **多種資料來源**：支援 CSV、JSON、SQLite、測試資料
- ✅ **完整範例**：包含 K 線圖、技術指標、情緒分析、交易信號
- ✅ **單元測試**：完整的測試覆蓋
- ✅ **開發規範**：詳細的程式開發規範書

## 🚀 快速開始

### 1. 安裝依賴

```bash
pip install -r requirements.txt
```

### 2. 執行應用程式

```bash
streamlit run app.py
```

### 3. 執行測試

```bash
python -m pytest tests/ -v
```

## 📁 專案結構

```
StreamlitDashBoard/
├── app.py                 # 主應用程式
├── src/
│   ├── data_loader.py     # 資料載入模組
│   └── stock_analyzer.py  # 股票分析模組
├── tests/
│   ├── test_data_loader.py
│   └── test_stock_analyzer.py
├── data/                  # 測試資料目錄
├── config/                # 設定檔目錄
├── requirements.txt
└── README.md
```

## 🎯 主要功能

### 1. 資料載入
- CSV 檔案讀取
- JSON 檔案讀取
- SQLite 資料庫查詢
- 測試資料產生

### 2. 視覺化
- K 線圖（Candlestick Chart）
- 移動平均線（MA5, MA20）
- RSI 指標
- MACD 指標
- 情緒分析圖表

### 3. 分析功能
- 技術指標計算
- 情緒分析
- 交易信號產生
- 統計資訊

## 📊 使用範例

### 載入資料

```python
from src.data_loader import DataLoader

loader = DataLoader()
df = loader.load_csv("data/stock_data.csv")
```

### 計算技術指標

```python
from src.stock_analyzer import StockAnalyzer

analyzer = StockAnalyzer()
df_with_indicators = analyzer.add_ma_to_df(df, periods=[5, 20])
df_with_rsi = analyzer.add_rsi_to_df(df_with_indicators)
```

### 產生交易信號

```python
signal_df = analyzer.generate_trading_signal(df)
print(signal_df)
```

## 🧪 測試

執行所有測試：

```bash
python -m pytest tests/ -v
```

執行特定測試：

```bash
python -m pytest tests/test_data_loader.py -v
```

## 📚 學習重點

1. **Streamlit 基礎**
   - 側邊欄設定
   - 圖表顯示
   - 互動元件

2. **DataFrame 操作**
   - 資料載入與轉換
   - 技術指標計算
   - 資料視覺化

3. **Dashboard 設計**
   - 版面配置
   - 元件排列
   - 使用者體驗

## 📖 相關文檔

- [程式開發規範書](docs/程式開發規範書.md)
- [架構圖](docs/架構圖.html)
- [API 文檔](docs/API文檔.md)

## 🤝 貢獻

歡迎提交 Issue 和 Pull Request！

## 📝 授權

MIT License





















