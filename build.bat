@echo off
if not exist .venv\Scripts\python.exe (echo Hay chay setup.bat truoc. & exit /b 1)
.venv\Scripts\python -m PyInstaller --noconfirm --windowed --name AI-Font-Studio --collect-all PySide6 --collect-all cv2 desktop.py
if errorlevel 1 exit /b 1
echo Da tao thu muc dist\AI-Font-Studio. Hay kiem tra tren Windows.
pause
