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
    pause
    exit /b 1
)

REM PyInstaller 설치 확인
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller 설치 중...
    pip install pyinstaller
)

echo.
echo 빌드 중... (잠시만 기다려주세요)
echo.

REM 매니페스트 파일 생성 (관리자 권한 요청)
echo ^<?xml version="1.0" encoding="UTF-8" standalone="yes"?^> > app.manifest
echo ^<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0"^> >> app.manifest
echo   ^<trustInfo xmlns="urn:schemas-microsoft-com:asm.v3"^> >> app.manifest
echo     ^<security^> >> app.manifest
echo       ^<requestedPrivileges^> >> app.manifest
echo         ^<requestedExecutionLevel level="requireAdministrator" uiAccess="false"/^> >> app.manifest
echo       ^</requestedPrivileges^> >> app.manifest
echo     ^</security^> >> app.manifest
echo   ^</trustInfo^> >> app.manifest
echo ^</assembly^> >> app.manifest

REM 단일 실행 파일로 빌드 (매니페스트 포함)
pyinstaller --onefile ^
    --windowed ^
    --name "mouse_recorder" ^
    --hidden-import=keyboard ^
    --hidden-import=psutil ^
    --hidden-import=pyautogui ^
    --hidden-import=PIL ^
    --clean ^
    --uac-admin ^
    mouse_recorder.py

if errorlevel 1 (
    echo [오류] 빌드 실패
    pause
    exit /b 1
)

echo.
echo 빌드 완료! dist 폴더에 실행 파일이 생성되었습니다.
echo.
pause

