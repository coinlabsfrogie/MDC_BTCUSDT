import pandas as pd
import os

# 현재 폴더의 daily_data 폴더 경로 설정
current_folder = os.path.dirname(os.path.abspath(__file__))
target_folder = os.path.join(current_folder, "daily_data")

# 1. 파일 찾기 (가장 최근 파일 하나만 확인)
files = [f for f in os.listdir(target_folder) if f.endswith('.csv')]
files.sort()

if not files:
    print("❌ 'daily_data' 폴더에 CSV 파일이 없습니다.")
else:
    target_file = files[-1] # 가장 최근 파일
    full_path = os.path.join(target_folder, target_file)
    
    print(f"📄 파일명: {target_file}")
    print("-" * 30)
    
    # 2. CSV 읽어서 컬럼명 출력
    try:
        df = pd.read_csv(full_path)
        print("📊 발견된 컬럼 이름들 (복사해서 알려주세요):")
        print(list(df.columns))
        print("-" * 30)
        print("첫 3줄 데이터 미리보기:")
        print(df.head(3))
    except Exception as e:
        print(f"읽기 실패: {e}")