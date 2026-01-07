# 📦 프로젝트 이관 및 실행 가이드 (Mac Mini)

이 문서는 MacBook에서 작업한 내용을 Mac Mini로 옮기고, 작업을 재개하는 방법을 안내합니다.

## 1. 파일 이동 (Code Transfer)

가장 권장하는 방법은 **GitHub**를 사용하는 것입니다.

### Step 1: MacBook (현재 기기)에서
터미널에서 다음 명령어를 실행하여 소스코드를 Git에 올립니다.
(GitHub에 빈 레포지토리를 먼저 생성해야 합니다)

```bash
cd /Users/frogie/개발/FRoGie/MDC_BTCUSDT
git init
git add .
git commit -m "Phase 3 Complete: Collecting Data Logic"
git branch -M main
git remote add origin <당신의_GITHUB_REPO_주소>
git push -u origin main
```

### Step 2: Mac Mini (이동할 기기)에서
터미널을 열고 프로젝트를 내려받습니다.

```bash
# 원하는 폴더로 이동
cd ~/개발
git clone <당신의_GITHUB_REPO_주소> MDC_BTCUSDT
cd MDC_BTCUSDT
```

---

## 2. 작업/대화 이어서 하기 (Context Resume)

Mac Mini의 Antigravity(AI)는 이전에 나눈 대화 기록을 직접 기억하지 못할 수 있습니다. 
하지만 걱정하지 마세요. 제가 **프로젝트의 기억(Artifacts)**을 `docs/` 폴더에 저장해두었습니다.

1. VS Code / IDE를 켭니다.
2. AI에게 다음과 같이 말하세요:
   > "docs 폴더에 있는 task.md와 implementation_plan.md를 읽고 현재 프로젝트 진행 상황을 파악해줘. Phase 3까지 완료되었고, 이제 DB 연결해서 테스트해야 해."

이렇게 하면 AI가 즉시 상황을 인지하고 이어서 도와줄 수 있습니다.

---

## 3. 실행 환경 설정 (Setup on Mac Mini)

Mac Mini에서 코드를 실행하려면 다음 3가지가 필요합니다.

### 1) Python 패키지 설치
```bash
python3 -m pip install -r requirements.txt
```

### 2) 데이터베이스 실행 (필수!)
Mac Mini에 Docker가 설치되어 있다면 가장 쉽습니다.
```bash
docker-compose up -d
```
(만약 Docker가 없다면, Postgres & TimescaleDB를 직접 설치하고 실행해야 합니다.)

### 3) 실행 테스트
```bash
python3 main.py collector
```
---
이제 Mac Mini에서 뵙겠습니다! 🚀
