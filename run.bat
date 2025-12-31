@echo off
chcp 65001 >nul

REM 현재 디렉토리 저장
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

REM 관리자 권한 확인 및 요청
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo 관리자 권한이 필요합니다. UAC 창이 열립니다...
    powershell -Command "Start-Process -FilePath '%~f0' -WorkingDirectory '%SCRIPT_DIR%' -Verb RunAs"
    exit /b
)

REM 작업 디렉토리 확실히 설정
cd /d "%SCRIPT_DIR%"

echo ========================================
echo     마우스 위치 기록기 실행 중...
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
pip show pyautogui >nul 2>&1
if errorlevel 1 (
    echo 필요한 라이브러리가 설치되어 있지 않습니다.
    echo 설치를 진행합니다...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [오류] 라이브러리 설치에 실패했습니다.
        pause
        exit /b 1
    )
) else (
    REM pyautogui는 있지만 다른 라이브러리가 없을 수 있으므로 확인
    pip show keyboard >nul 2>&1
    if errorlevel 1 (
        echo 추가 라이브러리 설치를 진행합니다...
        pip install -r requirements.txt
        if errorlevel 1 (
            echo [오류] 라이브러리 설치에 실패했습니다.
            pause
            exit /b 1
        )
    )
)

echo.
echo 프로그램을 시작합니다...
echo 현재 디렉토리: %CD%
echo.

REM Python 프로그램 실행 (절대 경로 사용)
python "%SCRIPT_DIR%mouse_recorder.py"

REM 프로그램 종료 후 에러 체크
if errorlevel 1 (
    echo.
    echo [오류] 프로그램 실행 중 오류가 발생했습니다.
    pause
)

