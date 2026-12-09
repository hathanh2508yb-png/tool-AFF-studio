#!/bin/bash
cd "$(dirname "$0")" || exit 1

echo "=========================================="
echo "   AffiliStudio v2.2 - Dang khoi dong...  "
echo "=========================================="

if [ ! -x ".venv/bin/python" ]; then
  echo "Chua co moi truong .venv — dang tu dong cai dat goi..."
  UV_BIN=""
  if command -v uv >/dev/null 2>&1; then
    UV_BIN="$(command -v uv)"
  elif [ -x "$HOME/.local/bin/uv" ]; then
    UV_BIN="$HOME/.local/bin/uv"
  fi

  if [ -n "$UV_BIN" ]; then
    "$UV_BIN" venv --python 3.12 .venv && "$UV_BIN" pip install --python .venv/bin/python -e .
  else
    python3 -m venv .venv && .venv/bin/pip install --upgrade pip && .venv/bin/pip install -e .
  fi
fi

# Open browser shortly after server boots
(sleep 1.8 && open "http://127.0.0.1:8788") &

.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8788
