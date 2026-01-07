from sqlalchemy import create_engine, text

# DB 접속 정보 (아까 성공했던 정보 그대로)
db_url = "postgresql://postgres:password@localhost:5432/postgres"
engine = create_engine(db_url)

# 테이블 생성 SQL
# 바이낸스 현물 데이터 컬럼에 맞춰 설계했습니다.
create_table_sql = """
CREATE TABLE IF NOT EXISTS btc_usdt_1m (
    time                TIMESTAMPTZ NOT NULL,
    open                DOUBLE PRECISION,
    high                DOUBLE PRECISION,
    low                 DOUBLE PRECISION,
    close               DOUBLE PRECISION,
    volume              DOUBLE PRECISION,
    quote_asset_volume  DOUBLE PRECISION,
    number_of_trades    INTEGER,
    taker_buy_base_vol  DOUBLE PRECISION,
    taker_buy_quote_vol DOUBLE PRECISION
);
"""

# TimescaleDB의 핵심! 이 테이블을 '하이퍼테이블(Hypertable)'로 변환합니다.
# 이렇게 해야 시간이 지남에 따라 데이터가 자동으로 관리되고 속도가 빨라집니다.
convert_hypertable_sql = """
SELECT create_hypertable('btc_usdt_1m', 'time', if_not_exists => TRUE);
"""

with engine.connect() as conn:
    conn.execute(text(create_table_sql))
    conn.execute(text(convert_hypertable_sql))
    conn.commit()
    print("✅ btc_usdt_1m 테이블 생성 및 하이퍼테이블 변환 완료!")