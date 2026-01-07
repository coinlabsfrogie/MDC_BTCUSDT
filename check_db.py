import pandas as pd
from sqlalchemy import create_engine

# DB 접속
db_url = "postgresql://postgres:password@localhost:5432/postgres"
engine = create_engine(db_url)

print("--- [1] 1분봉 원본 데이터 확인 (최근 5개) ---")
query_1m = "SELECT * FROM btc_usdt_1m ORDER BY time DESC LIMIT 5;"
df_1m = pd.read_sql(query_1m, engine)
print(df_1m)

print("\n--- [2] 5분봉 자동 합산 데이터 확인 (최근 5개) ---")
# bucket이 5분 단위 시간입니다.
query_5m = "SELECT * FROM btc_usdt_5m ORDER BY bucket DESC LIMIT 5;"
df_5m = pd.read_sql(query_5m, engine)
print(df_5m)

print("\n--- [3] 1시간봉 자동 합산 데이터 확인 (최근 5개) ---")
# bucket이 1시간 단위 시간입니다.
query_1h = "SELECT * FROM btc_usdt_1h ORDER BY bucket DESC LIMIT 5;"
df_1h = pd.read_sql(query_1h, engine)
print(df_1h)