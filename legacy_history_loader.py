import time
import datetime
import gspread
import ccxt
import json
from oauth2client.service_account import ServiceAccountCredentials

# ----------------설정----------------
JSON_FILE = 'frogie-system-BTCUSDT.json'

# [중요] 아까 연결에 성공했던 구글 시트의 전체 주소(URL)를 아래에 붙여넣으세요
SHEET_URL = 'https://docs.google.com/spreadsheets/d/1IRVVuQxghcMfAAgBr-hfCel-1kd-07pZLIrlVL_eu34/edit?gid=0#gid=0'

SYMBOL_RAW = 'BTCUSDT' 
SYMBOL_CCXT = 'BTC/USDT'

# 시작일: 2026년 1월 1일 00:00:00 (KST)
START_YEAR = 2026
START_MONTH = 1
START_DAY = 1
# ------------------------------------

def connect_google_sheet():
    """구글 시트 연결 (URL 방식)"""
    scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
    creds = ServiceAccountCredentials.from_json_keyfile_name(JSON_FILE, scope)
    client = gspread.authorize(creds)
    # URL로 열기
    return client.open_by_url(SHEET_URL).sheet1

def get_timestamp_ms(year, month, day):
    """KST 날짜를 UTC 밀리초 타임스탬프로 변환"""
    dt = datetime.datetime(year, month, day, 0, 0, 0)
    dt_utc = dt - datetime.timedelta(hours=9)
    return int(dt_utc.timestamp() * 1000)

def get_kst_time_str(timestamp_ms):
    """타임스탬프를 KST 문자열로 변환 (문자열이 들어오면 숫자로 변환)"""
    # [수정된 부분] 들어온 데이터가 문자열일 수 있으므로 정수(int)로 변환
    timestamp_ms = int(timestamp_ms) 
    
    utc_dt = datetime.datetime.fromtimestamp(timestamp_ms / 1000, datetime.timezone.utc)
    kst_dt = utc_dt + datetime.timedelta(hours=9)
    return kst_dt.strftime('%Y-%m-%d %H:%M:%S')

def fetch_and_upload_history():
    print("과거 데이터 수집 시작... (시간이 조금 걸릴 수 있습니다)")
    exchange = ccxt.binance()
    
    try:
        ws = connect_google_sheet()
    except Exception as e:
        print(f"구글 시트 연결 실패: {e}")
        print("SHEET_URL이 정확한지 다시 확인해주세요.")
        return

    # 1. 헤더 초기화
    header = [
        '시작 시각 (KST)', '시가', '고가', '저가', '종가', 
        '거래량(BTC)', '거래금액(USDT)', '체결 건수', 
        '매수량 (시장가)', '매수금액 (시장가)', 
        '매수호가', '매도호가', '종료 시각 (KST)'
    ]
    ws.clear()
    ws.append_row(header)
    ws.freeze(rows=1)

    # 2. 데이터 수집 루프
    start_ts = get_timestamp_ms(START_YEAR, START_MONTH, START_DAY)
    now_ts = int(time.time() * 1000)
    all_rows = []

    print(f"수집 구간: 2026-01-01 ~ 현재")

    while start_ts < now_ts:
        # 바이낸스 Raw API로 1000개씩 긁어오기
        try:
            klines = exchange.publicGetKlines({
                'symbol': SYMBOL_RAW,
                'interval': '1m',
                'startTime': start_ts,
                'limit': 1000
            })
        except Exception as e:
            print(f"바이낸스 API 오류: {e}")
            time.sleep(1)
            continue

        if not klines:
            break

        # 가장 마지막 데이터의 시간 + 1분으로 다음 시작점 갱신
        # [수정] 여기서도 안전하게 int로 변환
        last_kline_ts = int(klines[-1][0])
        start_ts = last_kline_ts + 60000 

        # 데이터 가공
        for k in klines:
            row = [
                get_kst_time_str(k[0]),      # 시작 시각 (함수 내부에서 int 변환됨)
                float(k[1]), float(k[2]), float(k[3]), float(k[4]), # OHLC
                float(k[5]), float(k[7]), int(k[8]),  # Vol, QuoteVol, Count
                float(k[9]), float(k[10]),            # Taker Vol
                "-", "-",                             # 호가(과거 데이터 없음)
                get_kst_time_str(k[6])       # 종료 시각 (함수 내부에서 int 변환됨)
            ]
            all_rows.append(row)
        
        print(f"데이터 {len(klines)}개 수집 완료... (누적 {len(all_rows)}개)")
        time.sleep(0.1) # API 매너 호출

    # 3. 최신순 정렬 (Newest on Top)
    all_rows.reverse()

    print("구글 시트에 업로드 중... (데이터 양에 따라 1~2분 소요)")
    
    # 데이터가 많을 경우 오류가 날 수 있어 나눠서 올리거나 예외처리
    try:
        ws.append_rows(all_rows)
        print("✅ 과거 데이터 복구 완료!")
    except Exception as e:
        print(f"업로드 중 오류 발생: {e}")
        print("데이터가 너무 많을 수 있습니다. 나눠서 올리는 로직이 필요할 수 있습니다.")

if __name__ == "__main__":
    fetch_and_upload_history()