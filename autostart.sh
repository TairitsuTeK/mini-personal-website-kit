#!/usr/bin/env sh
cd "$(dirname "$0")" || exit 1

if [ -x ".venv/bin/python" ]; then
    PY=".venv/bin/python"
else
    PY="python3"
fi

echo "[INFO] 项目目录: $(pwd)"
echo "[INFO] 使用解释器: $PY"
echo "[INFO] 服务地址: http://127.0.0.1:8000"

exec "$PY" main.py
