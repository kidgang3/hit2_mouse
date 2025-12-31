@echo off
chcp 65001 >nul

REM 현재 디렉토리 저장
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo ========================================
echo     마우스 위치 기록기 빌드 중...
echo ========================================
echo.

REM Python이 설치되어 있는지 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo [오류] Python이 설치되어 있지 않거나 PATH에 등록되지 않았습니다.
    echo Python 3.7 이상을 설치해주세요.
    pause
    exit /b 1
)

REM 필요한 라이브러리 설치 확인 및 설치
echo 필요한 라이브러리를 확인하고 있습니다...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller가 설치되어 있지 않습니다.
    echo 설치를 진행합니다...
    pip install pyinstaller
    if errorlevel 1 (
        echo [오류] PyInstaller 설치에 실패했습니다.
        pause
        exit /b 1
    )
)

echo.
echo 빌드를 시작합니다...
echo.

REM PyInstaller로 단일 실행 파일 생성
pyinstaller --onefile ^
    --windowed ^
    --name "마우스위치기록기" ^
    --icon=NONE ^
    --add-data "requirements.txt;." ^
    --hidden-import=keyboard ^
    --hidden-import=psutil ^
    --hidden-import=pyautogui ^
    --hidden-import=PIL ^
    --hidden-import=tkinter ^
    --hidden-import=ctypes ^
    --hidden-import=json ^
    --hidden-import=threading ^
    --hidden-import=time ^
    --hidden-import=os ^
    --clean ^
    mouse_recorder.py

if errorlevel 1 (
    echo.
    echo [오류] 빌드 중 오류가 발생했습니다.
    pause
    exit /b 1
)

echo.
echo ========================================
echo     빌드 완료!
echo ========================================
echo.
echo 실행 파일 위치: dist\마우스위치기록기.exe
echo.
echo 빌드된 파일을 다른 컴퓨터에서 실행하려면:
echo - Windows 10 이상이 필요합니다
echo - 관리자 권한으로 실행해야 할 수 있습니다
echo.
pause

