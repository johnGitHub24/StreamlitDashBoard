"""
股票分析模組
提供技術指標計算、情緒分析等功能
所有函數都接受和返回 DataFrame

本模組示範：
- pandas DataFrame 的進階操作（rolling, ewm, diff 等）
- 技術指標的數學計算（MA, RSI, MACD）
- 列表推導式和生成器表達式
- 字典操作和資料結構轉換
"""
import pandas as pd  # 資料處理
import numpy as np  # 數值計算
from typing import Dict, List, Optional  # 類型提示


class StockAnalyzer:
    """
    股票分析器 - 基於 DataFrame 操作
    
    設計原則：
    - 所有函數接受 DataFrame 作為輸入
    - 所有函數返回 DataFrame 或 Series
    - 不修改原始 DataFrame（使用 .copy()）
    """
    
    @staticmethod
    def calculate_ma(df: pd.DataFrame, period: int = 5, column: str = 'close_price') -> pd.Series:
        """
        計算移動平均線（Moving Average），返回 Series
        
        參數：
            df (pd.DataFrame)：股票資料
            period (int)：移動平均週期，預設 5
            column (str)：計算的價格欄位，預設 'close_price'
        
        返回：
            pd.Series：移動平均線數值
        
        說明：
            - df[column]：選取指定欄位，返回 Series
            - .rolling(window=period)：建立滾動視窗物件
            - .mean()：計算視窗內的平均值
            - 前 period-1 個值會是 NaN（因為資料不足）
        
        範例：
            calculate_ma(df, period=5)  # 計算 5 日移動平均
        """
        # 檢查欄位是否存在
        if column not in df.columns:
            # raise：拋出異常
            # ValueError：值錯誤異常
            raise ValueError(f"欄位 {column} 不存在於 DataFrame 中")
        
        # df[column]：選取指定欄位，返回 Series
        # .rolling(window=period)：建立滾動視窗
        #   window：視窗大小（週期）
        #   例如：window=5 表示每次取 5 個值
        # .mean()：計算視窗內的平均值
        # 結果：每個位置的值是前 period 個值的平均
        return df[column].rolling(window=period).mean()
    
    @staticmethod
    def add_ma_to_df(df: pd.DataFrame, periods: List[int] = [5, 20], column: str = 'close_price') -> pd.DataFrame:
        """
        將移動平均線加入 DataFrame
        
        參數：
            df (pd.DataFrame)：股票資料
            periods (List[int])：移動平均週期列表，預設 [5, 20]
            column (str)：計算的價格欄位
        
        返回：
            pd.DataFrame：包含移動平均線的新 DataFrame
        
        說明：
            - df.copy()：複製 DataFrame，避免修改原始資料
            - f'ma{period}'：f-string，動態產生欄位名稱（如 'ma5', 'ma20'）
            - 迴圈計算多個週期的移動平均
        
        範例：
            df_with_ma = add_ma_to_df(df, periods=[5, 10, 20])
            # 結果：df 會新增 'ma5', 'ma10', 'ma20' 三個欄位
        """
        # df.copy()：建立 DataFrame 的副本
        # 重要：避免修改原始 DataFrame（函數式程式設計原則）
        df = df.copy()
        
        # for 迴圈：遍歷週期列表
        for period in periods:
            # f'ma{period}'：f-string 格式化字串
            # 例如：period=5 時，欄位名稱為 'ma5'
            # df[f'ma{period}']：在 DataFrame 中新增欄位
            df[f'ma{period}'] = StockAnalyzer.calculate_ma(df, period, column)
        return df
    
    @staticmethod
    def calculate_rsi(df: pd.DataFrame, period: int = 14, column: str = 'close_price') -> pd.Series:
        """
        計算 RSI 指標（Relative Strength Index，相對強弱指標），返回 Series
        
        參數：
            df (pd.DataFrame)：股票資料
            period (int)：RSI 週期，預設 14
            column (str)：計算的價格欄位
        
        返回：
            pd.Series：RSI 數值（範圍 0-100）
        
        說明：
            RSI 計算公式：
            1. 計算價格變化（delta）
            2. 分離上漲（gain）和下跌（loss）
            3. 計算平均漲幅和平均跌幅
            4. RS = 平均漲幅 / 平均跌幅
            5. RSI = 100 - (100 / (1 + RS))
            
            RSI 解讀：
            - RSI > 70：超買（可能下跌）
            - RSI < 30：超賣（可能上漲）
            - 30 < RSI < 70：正常範圍
        
        說明各步驟：
            - .diff()：計算與前一列的差值
            - .where()：條件篩選，符合條件保留原值，否則替換
            - .rolling().mean()：滾動平均
        """
        if column not in df.columns:
            raise ValueError(f"欄位 {column} 不存在於 DataFrame 中")
        
        # 步驟 1：計算價格變化（與前一列的差值）
        # .diff()：計算與前一列的差值
        # 第一列會是 NaN（因為沒有前一列）
        delta = df[column].diff()
        
        # 步驟 2：分離上漲和下跌
        # delta.where(delta > 0, 0)：如果 delta > 0 則保留，否則設為 0
        # 這樣就只保留上漲的部分（gain）
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        
        # -delta.where(delta < 0, 0)：如果 delta < 0 則取負值（變為正數），否則為 0
        # 這樣就只保留下跌的部分（loss，轉為正數）
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        # 步驟 3：計算 RS（相對強度）
        # 注意：如果 loss 為 0，會產生除零錯誤（但實際計算中不會發生）
        rs = gain / loss
        
        # 步驟 4：計算 RSI
        # 公式：RSI = 100 - (100 / (1 + RS))
        # 結果範圍：0-100
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def add_rsi_to_df(df: pd.DataFrame, period: int = 14, column: str = 'close_price') -> pd.DataFrame:
        """將 RSI 加入 DataFrame"""
        df = df.copy()
        df['rsi'] = StockAnalyzer.calculate_rsi(df, period, column)
        return df
    
    @staticmethod
    def calculate_macd(df: pd.DataFrame, column: str = 'close_price') -> Dict[str, pd.Series]:
        """
        計算 MACD 指標（Moving Average Convergence Divergence，指數平滑異同移動平均線）
        
        參數：
            df (pd.DataFrame)：股票資料
            column (str)：計算的價格欄位
        
        返回：
            Dict[str, pd.Series]：包含三個 Series 的字典
                - 'macd'：MACD 線
                - 'signal'：信號線
                - 'histogram'：柱狀圖（MACD - Signal）
        
        說明：
            MACD 計算步驟：
            1. 計算 12 日 EMA（指數移動平均）
            2. 計算 26 日 EMA
            3. MACD = 12日EMA - 26日EMA
            4. Signal = MACD 的 9 日 EMA
            5. Histogram = MACD - Signal
            
            MACD 解讀：
            - MACD > Signal：多頭訊號（可能上漲）
            - MACD < Signal：空頭訊號（可能下跌）
            - Histogram > 0：動能增強
            - Histogram < 0：動能減弱
        
        說明各步驟：
            - .ewm()：指數加權移動平均（Exponential Weighted Moving）
            - span：平滑參數（相當於週期）
            - adjust=False：使用標準的 EMA 公式
        """
        if column not in df.columns:
            raise ValueError(f"欄位 {column} 不存在於 DataFrame 中")
        
        # 步驟 1：計算 12 日 EMA（指數移動平均）
        # .ewm(span=12)：建立 12 日的指數加權視窗
        # .mean()：計算指數移動平均
        # EMA 比一般 MA 對近期價格更敏感
        ema12 = df[column].ewm(span=12, adjust=False).mean()
        
        # 步驟 2：計算 26 日 EMA
        ema26 = df[column].ewm(span=26, adjust=False).mean()
        
        # 步驟 3：計算 MACD 線
        # MACD = 快線（12日EMA）- 慢線（26日EMA）
        macd = ema12 - ema26
        
        # 步驟 4：計算信號線（Signal）
        # Signal = MACD 的 9 日 EMA
        signal = macd.ewm(span=9, adjust=False).mean()
        
        # 步驟 5：計算柱狀圖（Histogram）
        # Histogram = MACD - Signal
        # 用於觀察 MACD 和 Signal 的差距
        histogram = macd - signal
        
        # 返回字典，包含三個 Series
        return {
            'macd': macd,
            'signal': signal,
            'histogram': histogram
        }
    
    @staticmethod
    def add_macd_to_df(df: pd.DataFrame, column: str = 'close_price') -> pd.DataFrame:
        """將 MACD 指標加入 DataFrame"""
        df = df.copy()
        macd_data = StockAnalyzer.calculate_macd(df, column)
        df['macd'] = macd_data['macd']
        df['macd_signal'] = macd_data['signal']
        df['macd_histogram'] = macd_data['histogram']
        return df
    
    @staticmethod
    def analyze_sentiment(news_data: List[Dict]) -> pd.DataFrame:
        """
        分析情緒，返回包含情緒統計的 DataFrame
        
        參數：
            news_data (List[Dict])：新聞資料列表
                每個字典應包含 'title' 和 'content' 鍵
        
        返回：
            pd.DataFrame：包含情緒分析結果
                - sentiment：情緒分數（-1 到 1，正數表示正面）
                - positive：正面新聞數量
                - negative：負面新聞數量
                - neutral：中性新聞數量
                - total：總新聞數量
        
        說明：
            - 這是簡化的情緒分析（關鍵字匹配）
            - 實際應用應使用 NLP 模型（如 BERT、情感分析模型）
            - item.get()：安全取得字典值，如果鍵不存在返回預設值
            - any()：檢查是否有任何關鍵字在文字中
            - 生成器表達式：for kw in positive_keywords 產生布林值序列
        """
        # 如果沒有新聞資料，返回空結果
        if not news_data:
            return pd.DataFrame({
                'sentiment': [0.0],
                'positive': [0],
                'negative': [0],
                'neutral': [0]
            })
        
        # ========== 關鍵字定義 ==========
        # 正面關鍵字列表
        positive_keywords = ['漲', '升', '好', '利多', '成長', '突破', '上漲', '獲利']
        # 負面關鍵字列表
        negative_keywords = ['跌', '降', '壞', '利空', '衰退', '跌破', '下跌', '虧損']
        
        # 計數器初始化
        positive_count = 0
        negative_count = 0
        
        # ========== 遍歷新聞資料 ==========
        for item in news_data:
            # item.get('title', '')：安全取得標題，如果不存在返回空字串
            # item.get('content', '')：安全取得內容
            # str()：確保轉為字串
            # .lower()：轉為小寫（大小寫不敏感）
            text = str(item.get('title', '') + ' ' + item.get('content', '')).lower()
            
            # any()：檢查是否有任何條件為 True
            # 生成器表達式：for kw in positive_keywords 產生布林值
            # kw in text：檢查關鍵字是否在文字中
            if any(kw in text for kw in positive_keywords):
                positive_count += 1
            elif any(kw in text for kw in negative_keywords):
                negative_count += 1
        
        # ========== 計算統計 ==========
        total = len(news_data)  # 總新聞數
        neutral_count = total - positive_count - negative_count  # 中性新聞數
        
        # 情緒分數計算：(正面數 - 負面數) / 總數
        # 範圍：-1（全部負面）到 1（全部正面）
        # 三元運算子：如果 total > 0 則計算，否則為 0.0
        sentiment = (positive_count - negative_count) / total if total > 0 else 0.0
        
        # 返回結果 DataFrame
        return pd.DataFrame({
            'sentiment': [sentiment],
            'positive': [positive_count],
            'negative': [negative_count],
            'neutral': [neutral_count],
            'total': [total]
        })
    
    @staticmethod
    def generate_trading_signal(df: pd.DataFrame, rsi: Optional[pd.Series] = None, 
                               macd: Optional[Dict] = None) -> pd.DataFrame:
        """
        產生交易信號，返回包含信號的 DataFrame
        
        參數：
            df (pd.DataFrame)：股票資料
            rsi (Optional[pd.Series])：RSI 指標，可選（如果沒有會自動計算）
            macd (Optional[Dict])：MACD 指標字典，可選
        
        返回：
            pd.DataFrame：包含交易信號
                - signal：交易信號（'買入'/'賣出'/'持有'）
                - confidence：信心度（0-1）
                - buy_signals：買入信號數量
                - sell_signals：賣出信號數量
                - rsi：當前 RSI 值
                - macd_cross：MACD 是否穿越 Signal
        
        說明：
            - Optional：類型提示，表示參數可以是 None
            - 交易信號邏輯：
              1. RSI < 30：超賣，買入信號
              2. RSI > 70：超買，賣出信號
              3. MACD > Signal：多頭，買入信號
              4. MACD < Signal：空頭，賣出信號
              5. 價格趨勢：最近 5 日 vs 前 5 日
            - .iloc[-1]：取得最後一列的值
            - .iloc[-5:]：取得最後 5 列
            - .iloc[-10:-5]：取得倒數第 10 到第 6 列（不包含 -5）
        """
        # 檢查 DataFrame 是否為空
        if df.empty:
            return pd.DataFrame({'signal': ['無資料'], 'confidence': [0.0]})
        
        # ========== 自動計算技術指標 ==========
        # 如果沒有提供 RSI，自動計算
        # rsi is None：檢查是否為 None
        # rsi.empty：檢查 Series 是否為空
        if rsi is None or rsi.empty:
            rsi = StockAnalyzer.calculate_rsi(df)
        
        # 如果沒有提供 MACD，自動計算
        # not macd：檢查字典是否為空（空字典在布林上下文中為 False）
        if macd is None or not macd:
            macd = StockAnalyzer.calculate_macd(df)
        
        # 再次檢查計算結果是否為空
        if rsi.empty or macd['macd'].empty:
            return pd.DataFrame({'signal': ['無資料'], 'confidence': [0.0]})
        
        # ========== 取得最新值 ==========
        # .iloc[-1]：取得最後一列的值（最新值）
        latest_rsi = rsi.iloc[-1]
        latest_macd = macd['macd'].iloc[-1]  # MACD 線的最新值
        latest_signal = macd['signal'].iloc[-1]  # Signal 線的最新值
        
        # ========== 交易信號邏輯 ==========
        buy_signals = 0  # 買入信號計數
        sell_signals = 0  # 賣出信號計數
        confidence = 0.0  # 信心度（累積）
        
        # RSI 信號
        if latest_rsi < 30:  # 超賣：買入信號
            buy_signals += 1
            confidence += 0.3  # 每個信號增加 0.3 信心度
        elif latest_rsi > 70:  # 超買：賣出信號
            sell_signals += 1
            confidence += 0.3
        
        # MACD 信號
        if latest_macd > latest_signal:  # MACD 在 Signal 之上：買入信號
            buy_signals += 1
            confidence += 0.3
        else:  # MACD 在 Signal 之下：賣出信號
            sell_signals += 1
            confidence += 0.3
        
        # ========== 價格趨勢分析 ==========
        # 檢查是否有足夠的資料（至少 10 列）
        if 'close_price' in df.columns and len(df) >= 10:
            # .iloc[-5:]：取得最後 5 列（最近 5 日）
            # .mean()：計算平均值
            # .iloc[-10:-5]：取得倒數第 10 到第 6 列（前 5 日）
            # 計算：最近 5 日平均 - 前 5 日平均
            recent_trend = df['close_price'].iloc[-5:].mean() - df['close_price'].iloc[-10:-5].mean()
            
            if recent_trend > 0:  # 上漲趨勢：買入信號（較弱）
                buy_signals += 0.5  # 0.5 表示較弱的信號
            else:  # 下跌趨勢：賣出信號（較弱）
                sell_signals += 0.5
        
        # ========== 決定最終信號 ==========
        if buy_signals > sell_signals:
            signal = "買入"
        elif sell_signals > buy_signals:
            signal = "賣出"
        else:
            signal = "持有"
        
        # ========== 返回結果 ==========
        return pd.DataFrame({
            'signal': [signal],
            # min(confidence, 1.0)：確保信心度不超過 1.0
            'confidence': [min(confidence, 1.0)],
            'buy_signals': [buy_signals],
            'sell_signals': [sell_signals],
            'rsi': [latest_rsi],
            # macd_cross：MACD 是否在 Signal 之上（布林值）
            'macd_cross': [latest_macd > latest_signal]
        })
    
    @staticmethod
    def get_statistics(df: pd.DataFrame, price_column: str = 'close_price') -> pd.DataFrame:
        """
        取得統計資訊，返回 DataFrame
        
        參數：
            df (pd.DataFrame)：股票資料
            price_column (str)：要統計的價格欄位
        
        返回：
            pd.DataFrame：包含統計資訊
                - 統計項目：count, mean, std, min, 25%, 50%, 75%, max
                - 數值：對應的統計值
        
        說明：
            - .describe()：計算描述性統計
              包含：數量、平均值、標準差、最小值、25%分位數、中位數、75%分位數、最大值
            - stats.index：取得統計項目的名稱（Index 物件）
            - stats.values：取得統計數值（numpy array）
        """
        if price_column not in df.columns:
            return pd.DataFrame()
        
        # .describe()：計算描述性統計
        # 返回包含統計資訊的 Series
        # 索引：count, mean, std, min, 25%, 50%, 75%, max
        stats = df[price_column].describe()
        
        # 將 Series 轉換為更易讀的 DataFrame
        return pd.DataFrame({
            '統計項目': stats.index,  # 統計項目名稱
            '數值': stats.values  # 統計數值
        })
