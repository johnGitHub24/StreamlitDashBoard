"""
資料讀取模組
支援多種資料來源：JSON、CSV、SQL、檔案
所有資料統一返回 pandas DataFrame

本模組示範：
- 靜態方法的使用（@staticmethod）
- 檔案讀取操作（with 語句、上下文管理器）
- 錯誤處理（try-except）
- pandas DataFrame 的建立和操作
- 類型提示（Type Hints）
"""
import json  # JSON 格式處理
import pandas as pd  # 資料處理核心庫
import sqlite3  # SQLite 資料庫連接
from typing import Optional, Union  # 類型提示工具
from pathlib import Path  # 路徑處理（現代 Python 推薦方式）


class DataLoader:
    """
    資料載入器 - 統一返回 DataFrame
    
    設計模式：使用靜態方法，不需要實例化即可使用
    所有方法都返回 DataFrame，保持介面一致性
    """
    
    @staticmethod
    def load_json(file_path: str) -> pd.DataFrame:
        """
        讀取 JSON 檔案並轉換為 DataFrame
        
        參數：
            file_path (str)：JSON 檔案路徑
        
        返回：
            pd.DataFrame：解析後的資料
        
        說明：
            - with open()：上下文管理器，確保檔案正確關閉
            - encoding='utf-8'：指定編碼格式（支援中文）
            - json.load()：解析 JSON 格式
            - isinstance()：檢查資料類型
        """
        try:
            # with 語句：上下文管理器，自動處理檔案關閉
            # 'r'：讀取模式
            # encoding='utf-8'：UTF-8 編碼（支援中文）
            with open(file_path, 'r', encoding='utf-8') as f:
                # json.load()：從檔案物件讀取並解析 JSON
                # 返回 Python 物件（字典、列表等）
                data = json.load(f)
            
            # isinstance()：檢查物件是否為指定類型
            # 如果是列表，每個元素成為 DataFrame 的一行
            if isinstance(data, list):
                # pd.DataFrame(data)：直接從列表建立 DataFrame
                # 列表中的每個字典成為一行，字典的鍵成為欄位名稱
                return pd.DataFrame(data)
            # 如果是字典，需要包裝成列表才能建立 DataFrame
            elif isinstance(data, dict):
                # [data]：將字典包裝成列表
                return pd.DataFrame([data])
            else:
                # 其他類型返回空 DataFrame
                return pd.DataFrame()
        except Exception as e:
            # 異常處理：捕獲所有異常並顯示錯誤訊息
            # f-string：格式化字串，{e} 會被異常訊息取代
            print(f"讀取 JSON 錯誤: {e}")
            return pd.DataFrame()  # 發生錯誤時返回空 DataFrame
    
    @staticmethod
    def load_csv(file_path: str, **kwargs) -> pd.DataFrame:
        """
        讀取 CSV 檔案返回 DataFrame
        
        參數：
            file_path (str)：CSV 檔案路徑
            **kwargs：傳遞給 pd.read_csv() 的額外參數
                     例如：sep=',', header=0, encoding='utf-8' 等
        
        返回：
            pd.DataFrame：讀取的資料
        
        說明：
            - **kwargs：關鍵字參數解包，允許傳遞任意數量的參數
            - df.columns：取得欄位名稱的 Index 物件
            - .str.lower()：字串方法，將所有欄位名稱轉為小寫
        """
        try:
            # pd.read_csv()：讀取 CSV 檔案
            # **kwargs：將關鍵字參數解包傳遞給 read_csv
            # 例如：load_csv('file.csv', sep=';', encoding='big5')
            df = pd.read_csv(file_path, **kwargs)
            
            # 標準化欄位名稱為小寫
            # df.columns：取得欄位名稱的 Index
            # .str：字串存取器，可以對每個欄位名稱套用字串方法
            # .lower()：轉為小寫
            df.columns = df.columns.str.lower()
            return df
        except Exception as e:
            print(f"讀取 CSV 錯誤: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def load_sqlite(db_path: str, query: str) -> pd.DataFrame:
        """
        從 SQLite 讀取資料返回 DataFrame
        
        參數：
            db_path (str)：SQLite 資料庫檔案路徑
            query (str)：SQL 查詢語句
        
        返回：
            pd.DataFrame：查詢結果
        
        說明：
            - sqlite3.connect()：建立資料庫連接
            - pd.read_sql_query()：執行 SQL 查詢並返回 DataFrame
            - 記得要關閉連接（conn.close()）
        """
        try:
            # sqlite3.connect()：連接到 SQLite 資料庫
            # 如果資料庫不存在會自動建立
            conn = sqlite3.connect(db_path)
            
            # pd.read_sql_query()：執行 SQL 查詢
            # 第一個參數：SQL 查詢字串
            # 第二個參數：資料庫連接物件
            # 返回：查詢結果的 DataFrame
            df = pd.read_sql_query(query, conn)
            
            # 關閉資料庫連接（重要！避免資源洩漏）
            conn.close()
            
            # 標準化欄位名稱
            df.columns = df.columns.str.lower()
            return df
        except Exception as e:
            print(f"讀取 SQLite 錯誤: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def load_file(file_path: str) -> pd.DataFrame:
        """
        讀取文字檔案，嘗試解析為 DataFrame
        
        參數：
            file_path (str)：檔案路徑
        
        返回：
            pd.DataFrame：解析後的資料或包含檔案內容的 DataFrame
        
        說明：
            - 嵌套 try-except：先嘗試讀取檔案，再嘗試解析為 CSV
            - StringIO：將字串當作檔案物件使用
            - 如果解析失敗，將整個內容放入單行 DataFrame
        """
        try:
            # 讀取檔案內容
            with open(file_path, 'r', encoding='utf-8') as f:
                # f.read()：讀取整個檔案內容為字串
                content = f.read()
            
            # 嘗試解析為 CSV
            try:
                # StringIO：將字串包裝成檔案物件
                # 這樣就可以傳給 pd.read_csv() 使用
                from io import StringIO
                return pd.read_csv(StringIO(content))
            except:
                # 如果解析失敗（不是 CSV 格式），返回包含內容的 DataFrame
                # {'content': [content]}：建立只有一欄一行的 DataFrame
                return pd.DataFrame({'content': [content]})
        except Exception as e:
            print(f"讀取檔案錯誤: {e}")
            return pd.DataFrame()
    
    @staticmethod
    def auto_load(file_path: str) -> pd.DataFrame:
        """
        自動判斷檔案類型並載入為 DataFrame
        
        參數：
            file_path (str)：檔案路徑
        
        返回：
            pd.DataFrame：載入的資料
        
        說明：
            - Path()：現代 Python 路徑處理方式（pathlib 模組）
            - path.exists()：檢查檔案是否存在
            - path.suffix：取得檔案副檔名（包含點號，如 '.csv'）
            - 根據副檔名自動選擇對應的載入方法
        """
        # Path()：建立路徑物件（pathlib.Path）
        # 比傳統的 os.path 更現代、更易用
        path = Path(file_path)
        
        # path.exists()：檢查檔案或目錄是否存在
        if not path.exists():
            return pd.DataFrame()
        
        # path.suffix：取得檔案副檔名（如 '.csv', '.json'）
        # .lower()：轉為小寫，確保大小寫不敏感
        suffix = path.suffix.lower()
        
        # 根據副檔名選擇對應的載入方法
        if suffix == '.json':
            return DataLoader.load_json(file_path)
        elif suffix == '.csv':
            return DataLoader.load_csv(file_path)
        elif suffix in ['.db', '.sqlite']:  # in 運算子：檢查是否在列表中
            # SQLite 資料庫需要 SQL 查詢，使用預設查詢
            return DataLoader.load_sqlite(file_path, "SELECT * FROM stock_prices LIMIT 100")
        else:
            # 其他檔案類型嘗試當作文字檔案讀取
            return DataLoader.load_file(file_path)
    
    @staticmethod
    def create_sample_data(rows: int = 100) -> pd.DataFrame:
        """
        建立範例股票資料 DataFrame
        
        參數：
            rows (int)：資料筆數，預設 100
        
        返回：
            pd.DataFrame：包含模擬股票資料的 DataFrame
        
        說明：
            - pd.date_range()：產生日期範圍
            - np.random.seed()：設定隨機種子（確保結果可重現）
            - np.cumsum()：累積和（模擬股價隨機遊走）
            - np.random.randn()：標準常態分布隨機數
            - np.random.randint()：整數隨機數
        """
        import numpy as np
        from datetime import datetime, timedelta
        
        # pd.date_range()：產生日期範圍
        # start：開始日期（現在往前推 rows 天）
        # end：結束日期（現在）
        # freq='D'：頻率為每日（Day）
        # 返回：DatetimeIndex 物件
        dates = pd.date_range(
            start=datetime.now() - timedelta(days=rows),  # timedelta：時間差
            end=datetime.now(),
            freq='D'  # 'D' = Daily（每日）
        )
        
        # np.random.seed(42)：設定隨機種子
        # 相同種子會產生相同的隨機數序列，確保結果可重現
        np.random.seed(42)
        
        base_price = 100  # 基礎價格
        
        # np.random.randn(len(dates))：產生標準常態分布的隨機數陣列
        # np.cumsum()：累積和，模擬股價的隨機遊走過程
        # * 2：放大波動幅度
        # 結果：模擬的收盤價序列
        prices = base_price + np.cumsum(np.random.randn(len(dates)) * 2)
        
        # 建立包含股票資料的 DataFrame
        df = pd.DataFrame({
            'date': dates,  # 日期欄位
            # 開盤價：收盤價加上隨機波動
            'open_price': prices + np.random.randn(len(dates)) * 1,
            # 最高價：收盤價加上絕對值的隨機波動（確保 >= 收盤價）
            # np.abs()：取絕對值
            'high_price': prices + np.abs(np.random.randn(len(dates)) * 2),
            # 最低價：收盤價減去絕對值的隨機波動（確保 <= 收盤價）
            'low_price': prices - np.abs(np.random.randn(len(dates)) * 2),
            'close_price': prices,  # 收盤價
            # 成交量：隨機整數，範圍在 1000000 到 10000000
            # np.random.randint(低, 高, 數量)：產生指定範圍的隨機整數
            'volume': np.random.randint(1000000, 10000000, len(dates))
        })
        
        return df



"""
執行結果說明（示例）
隨機數序列: [ 0.49671415 -0.1382643   0.64768854  1.52302986 -0.23415337]

累積和: [ 0.9934283  0.7178997  1.9632768  4.0093365  3.5410298]

模擬收盤價: [100.9934283  100.7178997  101.9632768  104.0093365  103.5410298]

                  date  open_price  high_price  low_price  close_price    volume
0 2025-11-11 21:45:54  101.721850  102.987958  98.254232  100.993428  4327844
1 2025-11-12 21:45:54  101.156772  102.365917  98.590060  100.717900  6300539
2 2025-11-13 21:45:54  103.605654  103.460493  98.645948  101.963277  8236873
3 2025-11-14 21:45:54  106.401597  106.969651 101.788303  104.009337  7277354
4 2025-11-15 21:45:54  104.667768  104.798041 101.121382  103.541030  7017799

逐步解釋

隨機數序列

np.random.randn(5) 產生了 5 個標準常態分布的隨機數（均值0，標準差1），例如：

[ 0.4967, -0.1383, 0.6477, 1.5230, -0.2342]


累積和

把隨機數乘以 2（放大波動），然後做累積和模擬價格走勢：

第一天: 0.4967*2 = 0.9934
第二天: 0.9934 + (-0.1383*2) = 0.9934 - 0.2766 = 0.7179
第三天: 0.7179 + 0.6477*2 = 0.7179 + 1.2954 = 1.9633
第四天: 1.9633 + 1.5230*2 = 1.9633 + 3.0460 = 4.0093
第五天: 4.0093 + (-0.2342*2) = 4.0093 - 0.4684 = 3.5410


收盤價

將累積和加上基礎價格100，得到每一天的收盤價：

[100.99, 100.72, 101.96, 104.01, 103.54]


開盤、最高、最低價

開盤價 = 收盤價 + 一點隨機波動（np.random.randn() * 1）

最高價 = 收盤價 + 正的隨機波動（np.abs(np.random.randn() * 2)）

最低價 = 收盤價 - 正的隨機波動（np.abs(np.random.randn() * 2)）

這樣可以模擬一天內價格的漲跌範圍。

成交量

介於 1,000,000 到 10,000,000 的隨機整數。

這樣的示例可以幫助你清楚看到：

隨機數如何模擬價格波動

累積和如何模擬股價的隨機遊走

如何產生符合股市規律的開盤、最高、最低價
"""