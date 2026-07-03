@echo off
REM ========================================
REM OneKnows ?鏈湴寮€鍙戝惎鍔ㄨ剼鏈?(Windows)
REM ========================================
REM
REM 浣跨敤规硶?REM   1. 棣栨杩愯鍓嶏細
REM      pip install -r requirements.txt
REM      copy .env.example .env
REM      堢紪杈?.env 濉叆 DEEPSEEK_API_KEY?REM
REM   2. 鍚姩?REM      run_dev.bat
REM
REM   3. 璁块棶?REM      API: http://localhost:8000/docs
REM      鍓嶇: http://localhost:3000
REM
REM 娉ㄦ剰?REM   - 浣跨敤 SQLite堟湰鍦伴浂渚濊禆岃 .env 涓?USE_SQLITE=true?REM   - 棣栨鍚姩浼氳嚜鍔ㄥ垱寤?one_knows.db 鍜屾墍鏈夎〃
REM

echo ========================================
echo OneKnows ?Local Development Server
echo ========================================

REM 妫€鏌?.env 囦欢
if not exist .env (
    echo [!] .env file not found. Copying from .env.example...
    copy .env.example .env
    echo [*] Please edit .env and set your DEEPSEEK_API_KEY
)

REM 鍒濆鍖栨暟鎹簱堥娆¤繍琛岋級
echo [*] Initializing database...
python seed.py

REM 鍚姩 FastAPI 鏈嶅姟鍣?echo [*] Starting FastAPI server at http://localhost:8000
echo [*] Swagger docs at http://localhost:8000/docs
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
