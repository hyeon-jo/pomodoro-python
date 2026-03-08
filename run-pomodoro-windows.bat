@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON=python"

where %PYTHON% >nul 2>nul
if errorlevel 1 (
  echo python을 찾을 수 없습니다.
  exit /b 1
)

if not exist "%ROOT%.venv\Scripts\python.exe" (
  echo [1/3] 가상환경 생성
  %PYTHON% -m venv "%ROOT%.venv"
)

echo [2/3] pip 최신화
"%ROOT%.venv\Scripts\python.exe" -m pip install --upgrade pip >nul
if errorlevel 1 (
  echo [2/3] pip 최신화 실패 (네트워크 이슈). 기존 환경으로 계속 진행합니다.
)

echo [3/3] 앱 실행
"%ROOT%.venv\Scripts\python.exe" "%ROOT%pomodoro_windows.py"
endlocal
