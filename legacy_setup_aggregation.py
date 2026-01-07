from sqlalchemy import create_engine, text

# DB 접속 정보
db_url = "postgresql://postgres:password@localhost:5432/postgres"
engine = create_engine(db_url)

# ★ 핵심 수정: isolation_level="AUTOCOMMIT" 추가
# 이 옵션이 있어야 "cannot run inside a transaction block" 에러가 사라집니다.
with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
    
    # 1. 5분봉 자동 집계 뷰 생성
    print("⏳ 5분봉 집계 설정 중...")
    try:
        conn.execute(text("""
            CREATE MATERIALIZED VIEW IF NOT EXISTS btc_usdt_5m
            WITH (timescaledb.continuous) AS
            SELECT
                time_bucket('5 minutes', time) AS bucket,
                FIRST(open, time) as open,
                MAX(high) as high,
                MIN(low) as low,
                LAST(close, time) as close,
                SUM(volume) as volume,
                SUM(quote_asset_volume) as quote_asset_volume,
                SUM(number_of_trades) as number_of_trades
            FROM btc_usdt_1m
            GROUP BY bucket;
        """))
        print("✅ 5분봉 자동 집계 설정 완료!")
    except Exception as e:
        print(f"⚠️ 5분봉 설정 중 메시지: {e}")

    # 2. 1시간봉 자동 집계 뷰 생성
    print("⏳ 1시간봉 집계 설정 중...")
    try:
        conn.execute(text("""
            CREATE MATERIALIZED VIEW IF NOT EXISTS btc_usdt_1h
            WITH (timescaledb.continuous) AS
            SELECT
                time_bucket('1 hour', time) AS bucket,
                FIRST(open, time) as open,
                MAX(high) as high,
                MIN(low) as low,
                LAST(close, time) as close,
                SUM(volume) as volume,
                SUM(quote_asset_volume) as quote_asset_volume,
                SUM(number_of_trades) as number_of_trades
            FROM btc_usdt_1m
            GROUP BY bucket;
        """))
        print("✅ 1시간봉 자동 집계 설정 완료!")
    except Exception as e:
        print(f"⚠️ 1시간봉 설정 중 메시지: {e}")

print("🎉 모든 DB 설정이 끝났습니다.")