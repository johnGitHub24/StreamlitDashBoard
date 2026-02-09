"""
Streamlit Dashboard 主應用程式
快速上手 Streamlit 和 Dashboard 開發

本檔案示範如何使用 Streamlit 建立互動式 Dashboard，包含：
- Streamlit 基礎元件使用（側邊欄、輸入框、圖表）
- pandas DataFrame 資料處理
- Plotly 互動式圖表繪製
- 資料快取機制
"""

# ==================== 匯入模組 ====================
import streamlit as st  # Streamlit 核心模組，用於建立 Web 應用程式
import pandas as pd  # pandas：資料處理和分析的核心庫，主要使用 DataFrame
import numpy as np  # NumPy：數值計算庫，用於產生隨機資料和數學運算
import plotly.graph_objects as go  # Plotly 圖形物件，用於建立自訂圖表（如 K 線圖）
import plotly.express as px  # Plotly Express：簡化的圖表 API，用於快速建立圖表
from datetime import datetime, timedelta  # 日期時間處理
from src.data_loader import DataLoader  # 自訂模組：資料載入器
from src.stock_analyzer import StockAnalyzer  # 自訂模組：股票分析器

# ==================== 頁面設定 ====================
# st.set_page_config()：設定 Streamlit 頁面的全域配置
# 必須在所有其他 Streamlit 命令之前呼叫
st.set_page_config(
    page_title="AI Stock Insight Dashboard",  # 瀏覽器標籤頁標題
    page_icon="📈",  # 瀏覽器標籤頁圖示（支援 emoji）
    layout="wide",  # 版面模式："wide"（寬版）或 "centered"（置中）
    initial_sidebar_state="expanded"  # 側邊欄初始狀態："expanded"（展開）或 "collapsed"（收合）
)

# ==================== 頁面標題 ====================
# st.title()：顯示大標題（H1 等級）
st.title("📈 AI Stock Insight Dashboard")
# st.markdown()：顯示 Markdown 格式文字，"---" 是水平分隔線
st.markdown("---")

# ==================== 側邊欄設定 ====================
# with st.sidebar：上下文管理器，將內容放在側邊欄
# 側邊欄用於放置參數設定、選項等不佔主要內容區的元件
with st.sidebar:
    # st.header()：顯示標題（H2 等級）
    st.header("⚙️ 參數設定")
    
    # ========== 股票代號輸入 ==========
    # st.text_input()：文字輸入框元件
    # 參數說明：
    #   - "股票代號"：標籤文字
    #   - value="2330"：預設值
    #   - help：滑鼠懸停時顯示的提示文字
    # 返回值：使用者輸入的字串
    symbol = st.text_input("股票代號", value="2330", help="輸入股票代號，例如：2330")
    
    # ========== 日期區間選擇 ==========
    # st.columns()：建立多欄版面，參數為欄數
    # 返回一個包含欄位物件的列表，可用 with 語句指定內容放在哪一欄
    col1, col2 = st.columns(2)  # 建立 2 欄版面
    
    with col1:  # 在第一欄放置開始日期選擇器
        # st.date_input()：日期選擇器元件
        # value 參數使用 datetime.now() - timedelta(days=365) 計算一年前的日期
        # timedelta：時間差物件，days=365 表示 365 天
        start_date = st.date_input(
            "開始日期",
            value=datetime.now() - timedelta(days=365),  # 預設值：一年前
            help="選擇開始日期"
        )
    with col2:  # 在第二欄放置結束日期選擇器
        end_date = st.date_input(
            "結束日期",
            value=datetime.now(),  # 預設值：今天
            help="選擇結束日期"
        )
    
    # ========== 資料來源選擇 ==========
    # st.subheader()：顯示子標題（H3 等級）
    st.subheader("📂 資料來源")
    
    # st.radio()：單選按鈕群組
    # 參數說明：
    #   - "選擇資料來源"：標籤文字
    #   - ["測試資料", ...]：選項列表
    # 返回值：使用者選擇的選項字串
    data_source = st.radio(
        "選擇資料來源",
        ["測試資料", "CSV 檔案", "JSON 檔案", "SQLite 資料庫"],
        help="選擇要使用的資料來源類型"
    )
    
    # ========== 根據資料來源顯示對應選項 ==========
    # 條件式顯示：根據使用者選擇的資料來源，動態顯示對應的檔案上傳元件
    if data_source == "CSV 檔案":
        # st.file_uploader()：檔案上傳元件
        # type=['csv']：限制只能上傳 CSV 檔案
        # 返回值：上傳的檔案物件（BytesIO），如果沒有上傳則為 None
        csv_file = st.file_uploader("上傳 CSV 檔案", type=['csv'])
    elif data_source == "JSON 檔案":
        json_file = st.file_uploader("上傳 JSON 檔案", type=['json'])
    elif data_source == "SQLite 資料庫":
        db_file = st.file_uploader("上傳 SQLite 資料庫", type=['db', 'sqlite'])
        # st.text_area()：多行文字輸入框，適合輸入 SQL 查詢語句
        sql_query = st.text_area("SQL 查詢", value="SELECT * FROM stock_prices LIMIT 100")
    
    # ========== 分析選項 ==========
    st.subheader("📊 分析選項")
    
    # st.checkbox()：核取方塊元件
    # value=True：預設為勾選狀態
    # 返回值：布林值（True/False）
    show_ma = st.checkbox("顯示移動平均線", value=True)
    show_rsi = st.checkbox("顯示 RSI 指標", value=True)
    show_macd = st.checkbox("顯示 MACD 指標", value=True)
    show_sentiment = st.checkbox("顯示情緒分析", value=True)

# ==================== 主內容區 ====================
# ========== 資料載入函數 ==========
# @st.cache_data：Streamlit 裝飾器，用於快取函數的返回值
# 作用：當函數參數相同時，直接返回快取的結果，避免重複計算
# 適用場景：資料載入、複雜計算等耗時操作
# 注意：被裝飾的函數必須是純函數（相同輸入產生相同輸出）
@st.cache_data
def load_data(data_source, **kwargs):
    """
    載入資料並返回 DataFrame
    
    參數：
        data_source (str)：資料來源類型
        **kwargs：關鍵字參數，包含檔案物件等
    
    返回：
        pd.DataFrame：載入的資料
    """
    loader = DataLoader()
    
    if data_source == "測試資料":
        # ========== 產生測試資料 ==========
        # pd.date_range()：產生日期範圍
        # start_date, end_date：開始和結束日期
        # freq='D'：頻率為每日（Day）
        # 返回：DatetimeIndex 物件
        dates = pd.date_range(start_date, end_date, freq='D')
        
        # np.random.seed(42)：設定隨機種子，確保每次執行產生相同的隨機數
        # 這對於測試和重現結果很重要
        np.random.seed(42)
        
        base_price = 100  # 基礎價格
        
        # np.random.randn(len(dates))：產生標準常態分布的隨機數陣列
        # np.cumsum()：累積和，模擬股價的隨機遊走
        # * 2：放大波動幅度
        prices = base_price + np.cumsum(np.random.randn(len(dates)) * 2)
        
        # pd.DataFrame()：建立 DataFrame 物件
        # 字典的鍵成為欄位名稱，值成為該欄位的資料
        df = pd.DataFrame({
            'date': dates,  # 日期欄位
            # 開盤價：收盤價加上隨機波動
            'open_price': prices + np.random.randn(len(dates)) * 1,
            # 最高價：收盤價加上絕對值的隨機波動（確保 >= 收盤價）
            'high_price': prices + np.abs(np.random.randn(len(dates)) * 2),
            # 最低價：收盤價減去絕對值的隨機波動（確保 <= 收盤價）
            'low_price': prices - np.abs(np.random.randn(len(dates)) * 2),
            'close_price': prices,  # 收盤價
            # 成交量：隨機整數，範圍在 1000000 到 10000000 之間
            'volume': np.random.randint(1000000, 10000000, len(dates))
        })
        return df
    
    elif data_source == "CSV 檔案" and 'csv_file' in kwargs and kwargs['csv_file']:
        # ========== 讀取 CSV 檔案 ==========
        # pd.read_csv()：讀取 CSV 檔案並轉換為 DataFrame
        # kwargs['csv_file']：從關鍵字參數取得上傳的檔案物件
        # 檔案物件（BytesIO）可以直接傳給 read_csv
        df = pd.read_csv(kwargs['csv_file'])
        
        # 標準化欄位名稱：將所有欄位名稱轉為小寫
        # df.columns：取得欄位名稱的 Index 物件
        # .str.lower()：字串方法，將每個欄位名稱轉為小寫
        if 'date' not in df.columns:
            df.columns = df.columns.str.lower()
        return df
    
    elif data_source == "JSON 檔案" and 'json_file' in kwargs and kwargs['json_file']:
        # ========== 讀取 JSON 檔案 ==========
        import json
        # json.load()：解析 JSON 格式的檔案
        # 返回 Python 物件（字典、列表等）
        data = json.load(kwargs['json_file'])
        
        # isinstance()：檢查物件類型
        # 如果 data 是列表，每個元素成為 DataFrame 的一行
        if isinstance(data, list):
            df = pd.DataFrame(data)
        else:
            # 如果是字典，需要用列表包裝才能建立 DataFrame
            df = pd.DataFrame([data])
        return df
    
    elif data_source == "SQLite 資料庫" and 'db_file' in kwargs and kwargs['db_file']:
        # ========== 讀取 SQLite 資料庫 ==========
        import sqlite3
        import tempfile
        
        # tempfile.NamedTemporaryFile()：建立臨時檔案
        # delete=False：檔案關閉後不自動刪除（因為後續還要用）
        # suffix='.db'：檔案副檔名
        # with 語句：上下文管理器，確保檔案正確關閉
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as tmp_file:
            # kwargs['db_file'].read()：讀取上傳檔案的內容（bytes）
            # tmp_file.write()：寫入臨時檔案
            tmp_file.write(kwargs['db_file'].read())
            tmp_path = tmp_file.name  # 取得臨時檔案路徑
        
        # sqlite3.connect()：連接到 SQLite 資料庫
        conn = sqlite3.connect(tmp_path)
        
        # kwargs.get()：安全取得參數，如果不存在則使用預設值
        query = kwargs.get('sql_query', 'SELECT * FROM stock_prices LIMIT 100')
        
        # pd.read_sql_query()：執行 SQL 查詢並返回 DataFrame
        df = pd.read_sql_query(query, conn)
        conn.close()  # 關閉資料庫連接
        return df
    
    return pd.DataFrame()

# ========== 載入資料 ==========
# 根據使用者選擇的資料來源，呼叫對應的載入函數
# locals()：取得當前作用域的所有區域變數字典
# 'csv_file' in locals()：檢查變數是否存在（因為條件式顯示可能沒有定義該變數）
if data_source == "CSV 檔案":
    # 三元運算子：csv_file if 'csv_file' in locals() else None
    # 如果變數存在則使用，否則傳 None
    df = load_data(data_source, csv_file=csv_file if 'csv_file' in locals() else None)
elif data_source == "JSON 檔案":
    df = load_data(data_source, json_file=json_file if 'json_file' in locals() else None)
elif data_source == "SQLite 資料庫":
    df = load_data(data_source, db_file=db_file if 'db_file' in locals() else None, 
                   sql_query=sql_query if 'sql_query' in locals() else "SELECT * FROM stock_prices LIMIT 100")
else:
    # 測試資料不需要額外參數
    df = load_data(data_source)

# ==================== 顯示資料 ====================
# df.empty：檢查 DataFrame 是否為空
if not df.empty:
    # ========== 資料預處理 ==========
    # 確保日期欄位存在並轉換為 datetime 類型
    if 'date' in df.columns:
        # pd.to_datetime()：將日期字串轉換為 datetime 類型
        df['date'] = pd.to_datetime(df['date'])
        # df.sort_values()：根據指定欄位排序
        # 'date'：排序依據的欄位
        # 預設為升序（ascending=True）
        df = df.sort_values('date')
    
    # ========== 資料概覽 ==========
    # f-string：格式化字串，{symbol} 會被變數值取代
    st.subheader(f"📊 股票 {symbol} 資料概覽")
    
    # 建立 4 欄版面用於顯示指標卡片
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        # st.metric()：顯示指標卡片（大數字 + 標籤）
        # len(df)：取得 DataFrame 的列數
        st.metric("資料筆數", len(df))
    
    with col2:
        if 'close_price' in df.columns:
            # df['close_price'].iloc[-1]：取得最後一列的收盤價
            # iloc：基於位置的索引，-1 表示最後一列
            # 三元運算子：如果 DataFrame 有資料則取值，否則為 0
            latest_price = df['close_price'].iloc[-1] if len(df) > 0 else 0
            # f"{latest_price:.2f}"：格式化為小數點後 2 位
            st.metric("最新價格", f"{latest_price:.2f}")
    
    with col3:
        if 'volume' in df.columns:
            # df['volume'].mean()：計算成交量的平均值
            avg_volume = df['volume'].mean() if len(df) > 0 else 0
            # f"{avg_volume:,.0f}"：格式化為整數，使用千分位逗號
            st.metric("平均成交量", f"{avg_volume:,.0f}")
    
    with col4:
        if 'close_price' in df.columns and len(df) > 1:
            # 計算期間價格變化：最後價格 - 最初價格
            price_change = df['close_price'].iloc[-1] - df['close_price'].iloc[0]
            st.metric("期間漲跌", f"{price_change:.2f}")
    
    # ========== 資料表格 ==========
    # st.expander()：可展開/收合的容器
    # 用於放置不常需要查看的內容，節省版面空間
    with st.expander("📋 查看原始資料"):
        # st.dataframe()：顯示 DataFrame 為互動式表格
        # use_container_width=True：表格寬度填滿容器
        st.dataframe(df, use_container_width=True)
    
    # ========== 圖表區 ==========
    st.subheader("📈 股價走勢圖")
    
    # 準備圖表資料：建立分析器實例
    analyzer = StockAnalyzer()
    
    # ========== K 線圖 ==========
    # all()：檢查所有條件是否都為 True
    # 這裡檢查是否同時存在開高低收四個價格欄位
    if 'date' in df.columns and all(col in df.columns for col in ['open_price', 'high_price', 'low_price', 'close_price']):
        # go.Figure()：建立 Plotly 圖形物件
        # 這是建立自訂圖表的基礎
        fig = go.Figure()
        
        # 繪製 K 線
        # fig.add_trace()：在圖表中加入一個資料序列（trace）
        # go.Candlestick()：建立 K 線圖（蠟燭圖）
        # 參數說明：
        #   - x：X 軸資料（日期）
        #   - open, high, low, close：開高低收價格
        #   - name：圖例中顯示的名稱
        fig.add_trace(go.Candlestick(
            x=df['date'],  # X 軸：日期
            open=df['open_price'],  # 開盤價
            high=df['high_price'],  # 最高價
            low=df['low_price'],  # 最低價
            close=df['close_price'],  # 收盤價
            name="K 線"  # 圖例名稱
        ))
        
        # ========== 移動平均線 ==========
        # 如果使用者勾選顯示移動平均線
        if show_ma and 'close_price' in df.columns:
            # 計算移動平均線並加入 DataFrame
            # df['ma5']：在 DataFrame 中新增欄位
            df['ma5'] = analyzer.calculate_ma(df, period=5)  # 5 日移動平均
            df['ma20'] = analyzer.calculate_ma(df, period=20)  # 20 日移動平均
            
            # go.Scatter()：建立散點圖/線圖
            # 用於繪製移動平均線
            fig.add_trace(go.Scatter(
                x=df['date'],  # X 軸：日期
                y=df['ma5'],  # Y 軸：MA5 數值
                name="MA5",  # 圖例名稱
                line=dict(color='blue', width=1)  # 線條樣式：藍色，寬度 1
            ))
            fig.add_trace(go.Scatter(
                x=df['date'],
                y=df['ma20'],
                name="MA20",
                line=dict(color='orange', width=1)  # 橙色線條
            ))
        
        # ========== 設定圖表版面 ==========
        # fig.update_layout()：更新圖表的版面設定
        fig.update_layout(
            title=f"股票 {symbol} K 線圖",  # 圖表標題
            xaxis_title="日期",  # X 軸標題
            yaxis_title="價格",  # Y 軸標題
            height=500,  # 圖表高度（像素）
            xaxis_rangeslider_visible=False  # 隱藏範圍滑桿（K 線圖預設會顯示）
        )
        
        # st.plotly_chart()：在 Streamlit 中顯示 Plotly 圖表
        # use_container_width=True：圖表寬度填滿容器
        st.plotly_chart(fig, use_container_width=True)
    
    # ========== 技術指標 ==========
    if 'close_price' in df.columns:
        # 建立 2 欄版面，左側顯示 RSI，右側顯示 MACD
        col1, col2 = st.columns(2)
        
        # ========== RSI 指標 ==========
        if show_rsi:
            with col1:
                st.subheader("📉 RSI 指標")
                # 計算 RSI 指標（返回 Series）
                rsi = analyzer.calculate_rsi(df)
                df['rsi'] = rsi  # 將 RSI 加入 DataFrame
                
                fig_rsi = go.Figure()
                # 繪製 RSI 線
                fig_rsi.add_trace(go.Scatter(
                    # 三元運算子：如果有日期欄位則用日期，否則用索引
                    x=df['date'] if 'date' in df.columns else df.index,
                    y=rsi,  # RSI 數值
                    name="RSI",
                    line=dict(color='purple', width=2)
                ))
                # fig_rsi.add_hline()：加入水平參考線
                # y=70：超買線（RSI > 70 表示超買）
                # line_dash="dash"：虛線樣式
                # annotation_text：線上的註解文字
                fig_rsi.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="超買 (70)")
                fig_rsi.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="超賣 (30)")
                # yaxis_range=[0, 100]：設定 Y 軸範圍（RSI 範圍是 0-100）
                fig_rsi.update_layout(height=300, yaxis_range=[0, 100])
                st.plotly_chart(fig_rsi, use_container_width=True)
        
        # ========== MACD 指標 ==========
        if show_macd:
            with col2:
                st.subheader("📊 MACD 指標")
                # calculate_macd 返回字典，包含 macd, signal, histogram 三個 Series
                macd_data = analyzer.calculate_macd(df)
                # 將 MACD 相關資料加入 DataFrame
                df['macd'] = macd_data['macd']
                df['macd_signal'] = macd_data['signal']
                df['macd_histogram'] = macd_data['histogram']
                
                fig_macd = go.Figure()
                # 繪製 MACD 線（藍色）
                fig_macd.add_trace(go.Scatter(
                    x=df['date'] if 'date' in df.columns else df.index,
                    y=macd_data['macd'],  # MACD 數值
                    name="MACD",
                    line=dict(color='blue', width=2)
                ))
                # 繪製 Signal 線（紅色）
                fig_macd.add_trace(go.Scatter(
                    x=df['date'] if 'date' in df.columns else df.index,
                    y=macd_data['signal'],  # Signal 數值
                    name="Signal",
                    line=dict(color='red', width=2)
                ))
                # 繪製 Histogram（柱狀圖，灰色）
                # go.Bar()：建立柱狀圖
                fig_macd.add_trace(go.Bar(
                    x=df['date'] if 'date' in df.columns else df.index,
                    y=macd_data['histogram'],  # Histogram 數值
                    name="Histogram",
                    marker_color='gray'  # 柱狀圖顏色
                ))
                fig_macd.update_layout(height=300)
                st.plotly_chart(fig_macd, use_container_width=True)
    
    # ========== 情緒分析 ==========
    if show_sentiment:
        st.subheader("💭 情緒分析")
        
        # ========== 模擬新聞資料 ==========
        # 列表推導式：建立包含多個字典的列表
        # 每個字典代表一則新聞，包含標題和內容
        news_data = [
            {"title": f"{symbol} 股價上漲", "content": "市場看好未來發展"},
            {"title": f"{symbol} 財報亮眼", "content": "營收成長超預期"},
            {"title": f"{symbol} 技術突破", "content": "突破關鍵阻力位"}
        ]
        
        # 分析情緒，返回 DataFrame
        sentiment_result = analyzer.analyze_sentiment(news_data)
        
        # ========== 從 DataFrame 取得值 ==========
        # sentiment_result['sentiment']：取得 sentiment 欄位的 Series
        # .iloc[0]：取得第一列的值（因為 DataFrame 只有一行）
        # 三元運算子：如果 DataFrame 不為空則取值，否則使用預設值
        sentiment_score = sentiment_result['sentiment'].iloc[0] if not sentiment_result.empty else 0.0
        positive_count = sentiment_result['positive'].iloc[0] if not sentiment_result.empty else 0
        negative_count = sentiment_result['negative'].iloc[0] if not sentiment_result.empty else 0
        neutral_count = sentiment_result['neutral'].iloc[0] if not sentiment_result.empty else 0
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("情緒分數", f"{sentiment_score:.2f}")
        with col2:
            st.metric("正面", positive_count)
        with col3:
            st.metric("負面", negative_count)
        with col4:
            st.metric("中性", neutral_count)
        
        # ========== 情緒圖表 ==========
        # 建立用於繪製圓餅圖的 DataFrame
        sentiment_df = pd.DataFrame({
            '類型': ['正面', '負面', '中性'],  # 類別名稱
            '數量': [positive_count, negative_count, neutral_count]  # 對應的數值
        })
        # px.pie()：使用 Plotly Express 建立圓餅圖
        # values='數量'：數值欄位
        # names='類型'：類別名稱欄位
        # title：圖表標題
        fig_sentiment = px.pie(sentiment_df, values='數量', names='類型', 
                              title="情緒分布")
        st.plotly_chart(fig_sentiment, use_container_width=True)
    
    # ========== 交易信號 ==========
    st.subheader("🎯 交易信號")
    
    if 'close_price' in df.columns and not df.empty:
        # ========== 準備技術指標資料 ==========
        # 三元運算子：如果使用者勾選顯示 RSI，則計算，否則建立空的 Series
        # pd.Series()：建立空的 Series 物件
        rsi = analyzer.calculate_rsi(df) if show_rsi else pd.Series()
        # 如果使用者勾選顯示 MACD，則計算，否則建立包含空 Series 的字典
        macd_data = analyzer.calculate_macd(df) if show_macd else {'macd': pd.Series(), 'signal': pd.Series()}
        
        # 產生交易信號（返回 DataFrame）
        signal_df = analyzer.generate_trading_signal(df, rsi, macd_data)
        
        # ========== 從 DataFrame 取得信號並顯示 ==========
        if not signal_df.empty:
            # 取得信號和信心度
            signal = signal_df['signal'].iloc[0]  # 交易信號（買入/賣出/持有）
            # 安全取得信心度，如果欄位不存在則為 0.0
            confidence = signal_df['confidence'].iloc[0] if 'confidence' in signal_df.columns else 0.0
            
            # 根據信號類型顯示不同顏色的訊息
            # st.success()：顯示成功訊息（綠色背景）
            # st.error()：顯示錯誤訊息（紅色背景）
            # st.info()：顯示資訊訊息（藍色背景）
            # f"{confidence:.2%}"：格式化為百分比，小數點後 2 位
            if signal == "買入":
                st.success(f"🟢 建議：{signal} (信心度: {confidence:.2%})")
            elif signal == "賣出":
                st.error(f"🔴 建議：{signal} (信心度: {confidence:.2%})")
            else:
                st.info(f"🟡 建議：{signal} (信心度: {confidence:.2%})")
        else:
            # st.warning()：顯示警告訊息（黃色背景）
            st.warning("⚠️ 無法產生交易信號")
    
    # ========== 統計資訊 ==========
    with st.expander("📊 統計資訊"):
        if 'close_price' in df.columns:
            # df[['close_price', 'volume']]：選取多個欄位（注意是雙層方括號）
            # .describe()：計算描述性統計（平均值、標準差、最小值、最大值等）
            # 返回包含統計資訊的 DataFrame
            st.dataframe(df[['close_price', 'volume']].describe(), use_container_width=True)
    
else:
    # 如果 DataFrame 為空，顯示警告訊息
    st.warning("⚠️ 請選擇資料來源並載入資料")

