"""
資料載入器單元測試
"""
import unittest
import pandas as pd
import json
import tempfile
import os
from pathlib import Path
import sys

# 加入專案路徑
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import DataLoader


class TestDataLoader(unittest.TestCase):
    """資料載入器測試類別"""
    
    def setUp(self):
        """測試前置設定"""
        self.loader = DataLoader()
        self.test_data_dir = Path(__file__).parent.parent / "data"
        self.test_data_dir.mkdir(exist_ok=True)
    
    def test_load_csv(self):
        """測試 CSV 載入"""
        # 建立測試 CSV
        df_test = pd.DataFrame({
            'date': ['2025-01-01', '2025-01-02'],
            'close_price': [100, 105],
            'volume': [1000000, 1200000]
        })
        
        csv_path = self.test_data_dir / "test.csv"
        df_test.to_csv(csv_path, index=False)
        
        # 測試載入
        df_loaded = self.loader.load_csv(str(csv_path))
        self.assertIsInstance(df_loaded, pd.DataFrame)
        self.assertEqual(len(df_loaded), 2)
        self.assertIn('close_price', df_loaded.columns)
        
        # 清理
        os.remove(csv_path)
    
    def test_load_json(self):
        """測試 JSON 載入"""
        # 建立測試 JSON
        json_data = [
            {"date": "2025-01-01", "close_price": 100, "volume": 1000000},
            {"date": "2025-01-02", "close_price": 105, "volume": 1200000}
        ]
        
        json_path = self.test_data_dir / "test.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f)
        
        # 測試載入
        df_loaded = self.loader.load_json(str(json_path))
        self.assertIsInstance(df_loaded, pd.DataFrame)
        self.assertEqual(len(df_loaded), 2)
        
        # 清理
        os.remove(json_path)
    
    def test_create_sample_data(self):
        """測試建立範例資料"""
        df = self.loader.create_sample_data(rows=10)
        self.assertIsInstance(df, pd.DataFrame)
        self.assertEqual(len(df), 10)
        self.assertIn('date', df.columns)
        self.assertIn('close_price', df.columns)
        self.assertIn('volume', df.columns)
    
    def test_load_nonexistent_file(self):
        """測試載入不存在的檔案"""
        df = self.loader.load_csv("nonexistent.csv")
        self.assertIsInstance(df, pd.DataFrame)
        self.assertTrue(df.empty)


if __name__ == '__main__':
    unittest.main()





















