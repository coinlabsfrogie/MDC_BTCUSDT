module.exports = {
  apps : [{
    name: "binance-daily-upload",       // PM2 리스트에 뜰 이름
    script: "./auto_uploader.py",       // 실행할 파일 경로
    interpreter: "/usr/bin/python3",    // 아까 확인한 파이썬 경로를 여기에 넣으세요!
    instances: 1,
    autorestart: false,                 // 중요! 작업 끝나면 꺼지게 둠 (계속 재시작 방지)
    cron_restart: "30 9 * * *",         // 매일 아침 09:30에 실행 (Crontab 문법과 동일)
    watch: false                        // 파일 변경 감지 끄기
  }]
}