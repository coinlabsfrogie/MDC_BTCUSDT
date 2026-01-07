from sqlalchemy import create_engine, text
import time

# DB 접속
db_url = "postgresql://postgres:password@localhost:5432/postgres"
engine = create_engine(db_url)

with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
    print("🧹 [1단계] 기존 데이터 싹 비우는 중 (청소)...")
    # CASCADE를 붙여서 이 테이블을 참조하는 5분봉/1시간봉 데이터도 같이 비웁니다.
    conn.execute(text("TRUNCATE TABLE btc_usdt_1m CASCADE;"))
    print("✅ 청소 완료! 이제 DB가 깨끗합니다.")

    print("\n🛑 [중요] 이제 터미널에서 'bulk_upload.py'를 딱 한 번만 실행하고 오세요!")
    print("   데이터 업로드가 다 끝나면 엔터(Enter) 키를 눌러주세요.")
    input("👉 (업로드 완료 후 엔터 누르기) ")

    print("\n🔄 [2단계] 5분봉/1시간봉 강제 계산 (Refresh) 시작...")
    
    # TimescaleDB에게 "과거 데이터 들어왔으니까 처음부터 끝까지 다시 계산해!"라고 명령하는 함수입니다.
    # NULL, NULL은 "전체 기간"을 의미합니다.
    try:
        conn.execute(text("CALL refresh_continuous_aggregate('btc_usdt_5m', NULL, NULL);"))
        print("✅ 5분봉 계산 완료!")
        
        conn.execute(text("CALL refresh_continuous_aggregate('btc_usdt_1h', NULL, NULL);"))
        print("✅ 1시간봉 계산 완료!")
    except Exception as e:
        print(f"❌ 계산 중 오류 발생: {e}")

print("\n🎉 모든 작업 완료! 이제 check_db.py를 다시 실행해보세요.")