"""
股票分析器單元測試
"""
import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
from pathlib import Path

# 加入專案路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.stock_analyzer import StockAnalyzer


class TestStockAnalyzer(unittest.TestCase):
    """股票分析器測試類別"""
    
    def setUp(self):
        """測試前置設定"""
        self.analyzer = StockAnalyzer()
        
        # 建立測試資料 DataFrame
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), 
                             end=datetime.now(), freq='D')
        np.random.seed(42)
        base_price = 100
        prices = base_price + np.cumsum(np.random.randn(len(dates)) * 2)
        
        self.df = pd.DataFrame({
            'date': dates,
            'open_price': prices + np.random.randn(len(dates)) * 1,
            'high_price': prices + np.abs(np.random.randn(len(dates)) * 2),
            'low_price': prices - np.abs(np.random.randn(len(dates)) * 2),
            'close_price': prices,
            'volume': np.random.randint(1000000, 10000000, len(dates))
        })
    
    def test_calculate_ma(self):
        """測試移動平均線計算"""
        ma5 = self.analyzer.calculate_ma(self.df, period=5)
        self.assertIsInstance(ma5, pd.Series)
        self.assertEqual(len(ma5), len(self.df))
        self.assertFalse(ma5.iloc[:4].notna().any())  # 前4個應該是 NaN
    
    def test_add_ma_to_df(self):
        """測試將 MA 加入 DataFrame"""
        df_with_ma = self.analyzer.add_ma_to_df(self.df, periods=[5, 20])
        self.assertIn('ma5', df_with_ma.columns)
        self.assertIn('ma20', df_with_ma.columns)
        self.assertEqual(len(df_with_ma), len(self.df))
    
    def test_calculate_rsi(self):
        """測試 RSI 計算"""
        rsi = self.analyzer.calculate_rsi(self.df, period=14)
        self.assertIsInstance(rsi, pd.Series)
        self.assertEqual(len(rsi), len(self.df))
        # RSI 應該在 0-100 之間
        valid_rsi = rsi.dropna()
        if len(valid_rsi) > 0:
            self.assertTrue((valid_rsi >= 0).all())
            self.assertTrue((valid_rsi <= 100).all())
    
    def test_add_rsi_to_df(self):
        """測試將 RSI 加入 DataFrame"""
        df_with_rsi = self.analyzer.add_rsi_to_df(self.df)
        self.assertIn('rsi', df_with_rsi.columns)
        self.assertEqual(len(df_with_rsi), len(self.df))
    
    def test_calculate_macd(self):
        """測試 MACD 計算"""
        macd_data = self.analyzer.calculate_macd(self.df)
        self.assertIn('macd', macd_data)
        self.assertIn('signal', macd_data)
        self.assertIn('histogram', macd_data)
        self.assertIsInstance(macd_data['macd'], pd.Series)
    
    def test_add_macd_to_df(self):
        """測試將 MACD 加入 DataFrame"""
        df_with_macd = self.analyzer.add_macd_to_df(self.df)
        self.assertIn('macd', df_with_macd.columns)
        self.assertIn('macd_signal', df_with_macd.columns)
        self.assertIn('macd_histogram', df_with_macd.columns)
    
    def test_analyze_sentiment(self):
        """測試情緒分析"""
        news_data = [
            {"title": "股價上漲", "content": "市場看好"},
            {"title": "財報亮眼", "content": "營收成長"},
            {"title": "股價下跌", "content": "市場擔憂"}
        ]
        
        sentiment_df = self.analyzer.analyze_sentiment(news_data)
        self.assertIsInstance(sentiment_df, pd.DataFrame)
        self.assertIn('sentiment', sentiment_df.columns)
        self.assertIn('positive', sentiment_df.columns)
        self.assertIn('negative', sentiment_df.columns)
    
    def test_generate_trading_signal(self):
        """測試交易信號產生"""
        signal_df = self.analyzer.generate_trading_signal(self.df)
        self.assertIsInstance(signal_df, pd.DataFrame)
        self.assertIn('signal', signal_df.columns)
        self.assertIn('confidence', signal_df.columns)
        self.assertIn(signal_df['signal'].iloc[0], ['買入', '賣出', '持有', '無資料'])
    
    def test_get_statistics(self):
        """測試統計資訊"""
        stats_df = self.analyzer.get_statistics(self.df)
        self.assertIsInstance(stats_df, pd.DataFrame)
        self.assertIn('統計項目', stats_df.columns)
        self.assertIn('數值', stats_df.columns)


if __name__ == '__main__':
    unittest.main()





















