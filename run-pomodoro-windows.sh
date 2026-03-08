#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$PROJECT_DIR"

if command -v python3 >/dev/null 2>&1; then
  PYTHON=python3
elif command -v python >/dev/null 2>&1; then
  PYTHON=python
else
  echo "python 또는 python3가 필요합니다."
  exit 1
fi

if [[ ! -d ".venv" ]]; then
  echo "[1/3] 가상환경 생성"
  "$PYTHON" -m venv .venv
fi

VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"

echo "[2/3] pip 최신화"
if ! "$VENV_PYTHON" -m pip install --upgrade pip >/dev/null 2>&1; then
  echo "[2/3] pip 최신화 실패 (네트워크 이슈). 기존 환경으로 계속 진행합니다."
fi

echo "[3/3] 앱 실행"
"$VENV_PYTHON" pomodoro_windows.py
