# Windows Pomodoro (Tkinter)

메뉴바/트레이 없이 **윈도우 창 앱**으로 실행되는 뽀모도로입니다.  
기존 맥 앱 구성(시간 선택, 시작/일시정지, 초기화, 세션 전환)을 윈도우 창으로 동일하게 옮겼습니다.

알림은 시스템 알림 없이 사운드(세션 종료 시 5회)만 사용합니다.

## 실행 방법

1. Python 3.10+ 설치
2. 아래 스크립트로 1회 실행

```bash
cd "/Users/hyeon/Documents/Work/WidnowsApps/pomodoro"
chmod +x run-pomodoro-windows.sh
./run-pomodoro-windows.sh
```

또는 Windows PowerShell/명령프롬프트에서는 같은 폴더에서:

```bat
cd "C:\Users\...\Documents\Work\WidnowsApps\pomodoro"
run-pomodoro-windows.bat
```

실행 과정: 가상환경 생성(없으면) → pip 최신화(실패 시 경고만) → 앱 실행.

수동 실행(권장 아님):

```bash
cd "/Users/hyeon/Documents/Work/WidnowsApps/pomodoro"
python pomodoro_windows.py
```

## 배포 패키지 생성

```bash
chmod +x build-pomodoro-windows-dist.sh
./build-pomodoro-windows-dist.sh
```

출력:
- `release/pomodoro-windows-dist-YYYYMMDD-HHMMSS/` 디렉토리
- `release/pomodoro-windows-dist-YYYYMMDD-HHMMSS.zip` (zip 사용 가능할 때)

내용은 다음 중 하나입니다.
- `PomodoroWindows` 또는 `PomodoroWindows.exe` (빌드 성공 시)
- 소스 번들(빌드 실패 시)

## 기능

- 시간 선택: 5 / 10 / 15 / 30 / 60 / 120분
- 시작/일시정지
- 초기화
- 집중 ↔ 휴식 자동 전환(휴식은 선택한 시간의 절반)
- 세션 완료 시 소리 울림(5회)
- 앱 종료 버튼
