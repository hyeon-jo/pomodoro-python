#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

if command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  echo "python이 필요합니다."
  exit 1
fi

TIMESTAMP="$(date +%Y%m%d-%H%M%S)"
APP_NAME="pomodoro-windows"
RELEASE_DIR="$PROJECT_DIR/release"
PACKAGE_DIR="$RELEASE_DIR/$APP_NAME-dist-$TIMESTAMP"
ARCHIVE_PATH="$PACKAGE_DIR.zip"
VENV_DIR="$PROJECT_DIR/.venv"
VENV_PYTHON="$VENV_DIR/bin/python"

log() {
  echo "[배포] $*"
}

log "[1/5] 배포 폴더 준비"
mkdir -p "$RELEASE_DIR"
rm -rf "$PACKAGE_DIR"
mkdir -p "$PACKAGE_DIR"

log "[2/5] 빌드용 가상환경 준비"
if [[ ! -d "$VENV_DIR" ]]; then
  "$PYTHON" -m venv "$VENV_DIR"
fi

if ! "$VENV_PYTHON" -m pip install --upgrade pip >/dev/null 2>&1; then
  log "pip 업그레이드 실패(네트워크 이슈). 기존 환경으로 계속 진행합니다."
fi

log "[3/5] 배포 실행 파일 빌드 시도"
HAS_BINARY=false
if "$VENV_PYTHON" -m pip install --upgrade pyinstaller >/dev/null 2>&1; then
  if "$VENV_PYTHON" -m PyInstaller --onefile --windowed --clean --name PomodoroWindows pomodoro_windows.py; then
    if [[ -f "$PROJECT_DIR/dist/PomodoroWindows" ]]; then
      cp "$PROJECT_DIR/dist/PomodoroWindows" "$PACKAGE_DIR/"
      HAS_BINARY=true
    elif [[ -f "$PROJECT_DIR/dist/PomodoroWindows.exe" ]]; then
      cp "$PROJECT_DIR/dist/PomodoroWindows.exe" "$PACKAGE_DIR/"
      HAS_BINARY=true
    fi
  else
    log "실행 파일 빌드 실패. 소스 패키지로 대체합니다."
  fi
else
  log "pyinstaller 설치 실패. 소스 패키지로 대체합니다."
fi

log "[4/5] 배포 파일 구성"
cp -p pomodoro_windows.py README.md run-pomodoro-windows.sh run-pomodoro-windows.bat "$PACKAGE_DIR/"

cat > "$PACKAGE_DIR/BUILD_INFO.txt" <<EOF
Project: $APP_NAME
Created: $TIMESTAMP
Platform: $(uname -s)
Python: $(command -v "$PYTHON")
Binary Included: $HAS_BINARY
EOF

if [[ "$HAS_BINARY" == "true" ]]; then
  if [[ -x "$PACKAGE_DIR/PomodoroWindows" ]]; then
    echo "PomodoroWindows" > "$PACKAGE_DIR/실행_안내.txt"
  elif [[ -f "$PACKAGE_DIR/PomodoroWindows.exe" ]]; then
    echo "PomodoroWindows.exe" > "$PACKAGE_DIR/실행_안내.txt"
  else
    echo "pomodoro_windows.py" > "$PACKAGE_DIR/실행_안내.txt"
  fi
else
  cat > "$PACKAGE_DIR/실행_안내.txt" <<'EOF'
소스 번들입니다.
실행: .venv 환경에서 python pomodoro_windows.py 또는 run-pomodoro-windows.bat
EOF
fi

log "[5/5] 압축 패키징"
if command -v zip >/dev/null 2>&1; then
  (cd "$RELEASE_DIR" && zip -qr "$(basename "$ARCHIVE_PATH")" "$(basename "$PACKAGE_DIR")")
  log "배포 완료: $ARCHIVE_PATH"
else
  log "zip이 없어 폴더만 생성되었습니다: $PACKAGE_DIR"
fi
