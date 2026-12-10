#!/bin/bash
cd "$(dirname "$0")" || exit 1

echo "====================================================="
echo "  Bang Dieu Khien AI Bridge (SO 1 <-> SO 2) — 0 VND  "
echo "====================================================="

if [ ! -x ".venv/bin/python" ]; then
  echo "Dang chuan bi moi truong Python cuc bo..."
  UV_BIN=""
  if command -v uv >/dev/null 2>&1; then
    UV_BIN="$(command -v uv)"
  elif [ -x "$HOME/.local/bin/uv" ]; then
    UV_BIN="$HOME/.local/bin/uv"
  fi
  if [ -n "$UV_BIN" ]; then
    "$UV_BIN" venv --python 3.12 .venv && "$UV_BIN" pip install --python .venv/bin/python -e .
  else
    python3 -m venv .venv && .venv/bin/pip install -e .
  fi
fi

# Open Control Panel in Coc Coc (BOSS's default browser) or system browser
(
  sleep 1.8
  if [ -d "/Applications/CocCoc.app" ]; then
    open -a "/Applications/CocCoc.app" "http://127.0.0.1:8790"
  else
    open "http://127.0.0.1:8790"
  fi
) &

# If already running on 8790, avoid duplicate crash and wait on existing instance
if curl -s -o /dev/null http://127.0.0.1:8790/api/bridge/status 2>/dev/null; then
  echo "Bang dieu khien AI Bridge dang chay san tai http://127.0.0.1:8790"
  wait
  exit 0
fi

.venv/bin/python -m uvicorn ai_bridge.server:app --host 127.0.0.1 --port 8790
