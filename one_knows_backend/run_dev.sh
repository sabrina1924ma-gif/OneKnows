#!/bin/bash
# ========================================
# OneKnows ?鏈湴寮€鍙戝惎鍔ㄨ剼鏈?(Linux/macOS)
# ========================================
#
# 浣跨敤规硶?#   1. 棣栨杩愯鍓嶏細
#      pip install -r requirements.txt
#      cp .env.example .env
#      堢紪杈?.env 濉叆 DEEPSEEK_API_KEY?#
#   2. 鍚姩?#      chmod +x run_dev.sh && ./run_dev.sh
#
#   3. 璁块棶?#      API: http://localhost:8000/docs
#      鍓嶇: http://localhost:3000

set -e

echo "========================================"
echo "OneKnows ?Local Development Server"
echo "========================================"

# 妫€鏌?.env 囦欢
if [ ! -f .env ]; then
    echo "[!] .env file not found. Copying from .env.example..."
    cp .env.example .env
    echo "[*] Please edit .env and set your DEEPSEEK_API_KEY"
fi

# 鍒濆鍖栨暟鎹簱堥娆¤繍琛岋級
echo "[*] Initializing database..."
python seed.py

# 鍚姩 FastAPI 鏈嶅姟鍣?echo "[*] Starting FastAPI server at http://localhost:8000"
echo "[*] Swagger docs at http://localhost:8000/docs"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
