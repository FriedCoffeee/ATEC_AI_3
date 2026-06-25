@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/3] 캐시 삭제...
for /d /r %%i in (__pycache__) do @if exist "%%i" rd /s /q "%%i"

echo [2/3] 패키지 확인...
python -m pip install -r requirements.txt -q

echo [3/3] 대시보드 실행...
python -m streamlit run app.py

pause
