import pandas as pd
from sqlalchemy import create_engine
import datetime
import os

# ==========================================
# [설정 구역]
# ==========================================
current_folder = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(current_folder, "daily_data")

DB_URL = "postgresql://postgres:password@localhost:5432/postgres"

# ★ 수정 완료: 정확한 컬럼 매핑
COLUMN_MAPPING = {
    '시작 시각 (KST)': 'time',
    '시가': 'open',
    '고가': 'high',
    '저가': 'low',
    '종가': 'close',
    '거래량(BTC)': 'volume',
    '거래금액(USDT)': 'quote_asset_volume',
    '체결 건수': 'number_of_trades',
    '매수량 (시장가)': 'taker_buy_base_vol',
    '매수금액 (시장가)': 'taker_buy_quote_vol'
}

def upload_yesterday_data():
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    date_str = yesterday.strftime("%y%m%d")
    
    file_name = f"BINANCE_BTCUSDT_1Min_{date_str}.csv"
    full_path = os.path.join(BASE_DIR, file_name)
    
    print(f"[{datetime.datetime.now()}] 자동 업로드 시작: {file_name}")

    if not os.path.exists(full_path):
        print(f"⚠️ 파일 없음: {full_path}")
        return

    try:
        engine = create_engine(DB_URL)
        df = pd.read_csv(full_path, header=0)
        df.rename(columns=COLUMN_MAPPING, inplace=True)
        
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
            
            required_cols = ['time', 'open', 'high', 'low', 'close', 'volume', 
                             'quote_asset_volume', 'number_of_trades']
            valid_cols = [c for c in required_cols if c in df.columns]
            df = df[valid_cols]

            df.to_sql('btc_usdt_1m', engine, if_exists='append', index=False, chunksize=1000)
            print(f"🎉 성공! {file_name} DB 저장 완료.")
        else:
            print("❌ 실패: 'time' 컬럼 매핑 실패.")

    except Exception as e:
        print(f"❌ 오류 발생: {e}")

if __name__ == "__main__":
    upload_yesterday_data()