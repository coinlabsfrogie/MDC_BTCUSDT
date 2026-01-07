import pandas as pd
from sqlalchemy import create_engine
import glob
import os

# ==========================================
# [설정 구역]
# ==========================================
# 현재 폴더 안의 'daily_data' 폴더를 바라보도록 설정
current_folder = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.join(current_folder, "daily_data")

DB_URL = "postgresql://postgres:password@localhost:5432/postgres"

# ★ 수정 완료: 확인된 컬럼명으로 정확하게 매핑
COLUMN_MAPPING = {
    '시작 시각 (KST)': 'time',      # 여기가 핵심이었습니다!
    '시가': 'open',
    '고가': 'high',
    '저가': 'low',
    '종가': 'close',
    '거래량(BTC)': 'volume',       # (BTC) 포함
    '거래금액(USDT)': 'quote_asset_volume', # (USDT) 포함
    '체결 건수': 'number_of_trades',
    '매수량 (시장가)': 'taker_buy_base_vol',
    '매수금액 (시장가)': 'taker_buy_quote_vol'
}

# ==========================================

def upload_all_files():
    engine = create_engine(DB_URL)
    
    search_pattern = os.path.join(BASE_DIR, "BINANCE_BTCUSDT_1Min_*.csv")
    all_files = glob.glob(search_pattern)
    all_files.sort()
    
    print(f"📂 검색 경로: {BASE_DIR}")
    print(f"📦 총 {len(all_files)}개의 CSV 파일을 발견했습니다.")

    for index, file_path in enumerate(all_files):
        file_name = os.path.basename(file_path)
        print(f"[{index+1}/{len(all_files)}] 처리 중: {file_name} ...", end=" ")
        
        try:
            df = pd.read_csv(file_path, header=0)
            
            # 컬럼 이름 변경 (한글 -> 영문 DB 컬럼명)
            df.rename(columns=COLUMN_MAPPING, inplace=True)
            
            if 'time' in df.columns:
                # 시간 변환: "2026-01-04 08:59:00" 같은 문자열 형식이므로 바로 변환
                df['time'] = pd.to_datetime(df['time'])
                
                # DB 저장에 필요한 컬럼만 선택
                required_cols = ['time', 'open', 'high', 'low', 'close', 'volume', 
                                 'quote_asset_volume', 'number_of_trades']
                valid_cols = [c for c in required_cols if c in df.columns]
                df = df[valid_cols]
                
                # DB에 넣기
                df.to_sql('btc_usdt_1m', engine, if_exists='append', index=False, chunksize=1000)
                print("✅ 성공!")
            else:
                print("❌ 실패: 'time'으로 변환된 컬럼이 없습니다.")
                print(f"   (매핑 후 컬럼들: {list(df.columns)})")
                
        except Exception as e:
            print(f"❌ 에러: {e}")

if __name__ == "__main__":
    upload_all_files()