import time
import datetime
import gspread
import ccxt
import json
import csv
import os
from oauth2client.service_account import ServiceAccountCredentials

# ----------------설정 부분----------------
JSON_FILE = 'frogie-system-BTCUSDT.json'
SHEET_URL = 'https://docs.google.com/spreadsheets/d/1IRVVuQxghcMfAAgBr-hfCel-1kd-07pZLIrlVL_eu34/edit?gid=0#gid=0' # [수정필요]

SYMBOL_CCXT = 'BTC/USDT'
SYMBOL_RAW = 'BTCUSDT'
DATA_DIR = 'daily_data'
# ----------------------------------------

def connect_google_sheet():
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(JSON_FILE, scope)
    client = gspread.authorize(creds)
    return client.open_by_url(SHEET_URL).sheet1

def get_kst_time_str(timestamp_ms):
    timestamp_ms = int(timestamp_ms)
    utc_dt = datetime.datetime.fromtimestamp(timestamp_ms / 1000, datetime.timezone.utc)
    kst_dt = utc_dt + datetime.timedelta(hours=9)
    return kst_dt.strftime('%Y-%m-%d %H:%M:%S')

def get_binance_extended_data():
    """실시간 데이터 수집 (내부 호출용)"""
    exchange = ccxt.binance()
    klines = exchange.publicGetKlines({'symbol': SYMBOL_RAW, 'interval': '1m', 'limit': 2})
    kline = klines[-2]
    orderbook = exchange.fetch_order_book(SYMBOL_CCXT, limit=5)
    
    return [
        get_kst_time_str(kline[0]),      
        float(kline[1]), float(kline[2]), float(kline[3]), float(kline[4]), 
        float(kline[5]), float(kline[7]), int(kline[8]),  
        float(kline[9]), float(kline[10]),            
        json.dumps(orderbook['bids']),                
        json.dumps(orderbook['asks']),                
        get_kst_time_str(kline[6])       
    ]

def get_data_with_retry(max_retries=5):
    """
    [핵심 추가 기능]
    데이터 수집 실패 시 바로 포기하지 않고,
    max_retries 만큼 반복해서 재시도합니다.
    """
    for attempt in range(max_retries):
        try:
            # 데이터 수집 시도
            return get_binance_extended_data()
        except Exception as e:
            print(f"⚠️ 데이터 수집 실패 ({attempt+1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                print("♻️ 2초 후 다시 시도합니다...")
                time.sleep(2)  # 2초 대기 후 재시도
            else:
                # 마지막 시도까지 실패하면 에러를 던짐
                print("❌ 최종 실패. 이번 분 데이터는 건너뜁니다.")
                raise e

def save_daily_csv_and_reset(ws):
    print("🔄 하루가 지났습니다. CSV 저장 및 시트 초기화를 진행합니다...")
    try:
        all_values = ws.get_all_values()
        if not all_values: return

        yesterday = datetime.datetime.now() - datetime.timedelta(days=1)
        date_str = yesterday.strftime('%y%m%d')
        filename = f"BINANCE_BTCUSDT_1Min_{date_str}.csv"
        
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
            
        file_path = os.path.join(DATA_DIR, filename)

        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerows(all_values)
        
        print(f"✅ CSV 저장 완료: {file_path}")

        ws.clear()
        header = [
            '시작 시각 (KST)', '시가', '고가', '저가', '종가', 
            '거래량(BTC)', '거래금액(USDT)', '체결 건수', 
            '매수량 (시장가)', '매수금액 (시장가)', 
            '매수호가', '매도호가', '종료 시각 (KST)'
        ]
        ws.append_row(header)
        ws.freeze(rows=1)
        print("🧹 구글 시트 초기화 완료. 새로운 하루를 시작합니다.")
        
    except Exception as e:
        print(f"❌ CSV 저장/초기화 중 오류 발생: {e}")
        # 초기화 실패 시 치명적이므로 로그를 남기거나 처리가 필요하지만,
        # 일단 진행하도록 둠

def main():
    print("🚀 시스템 시작... (재시도 로직 포함됨)")
    try:
        ws = connect_google_sheet()
        print(f"[{SYMBOL_CCXT}] 연결 성공!")
    except Exception as e:
        print(f"초기 설정 에러: {e}")
        return

    while True:
        try:
            now = datetime.datetime.now()
            sleep_seconds = 60 - now.second
            if sleep_seconds == 60: sleep_seconds = 0
            
            print(f"대기 중... {sleep_seconds}초 뒤 실행")
            time.sleep(sleep_seconds + 2) 
            
            # --- [변경] 재시도 함수를 통해 데이터 가져오기 ---
            try:
                data = get_data_with_retry(max_retries=5)
                # 시트에 쓰기 (시트 오류도 있을 수 있으니 여기도 try 내부)
                ws.insert_row(data, 2)
                print(f"[{data[0]}] 데이터 저장 완료")
            except Exception as e:
                # 5번 재시도 후에도 실패하면 로그 남기고 다음 분으로 넘어감 (멈추진 않음)
                print(f"💥 이번 분 데이터 저장 실패: {e}")

            # --- 오전 9시 체크 ---
            current_time = datetime.datetime.now()
            if current_time.hour == 9 and current_time.minute == 0:
                save_daily_csv_and_reset(ws)
            
        except Exception as e:
            # 루프 자체의 치명적 오류 (ex: 시간 계산 오류 등)
            print(f"⚠️ 시스템 루프 에러: {e}")
            time.sleep(10)

if __name__ == "__main__":
    main()