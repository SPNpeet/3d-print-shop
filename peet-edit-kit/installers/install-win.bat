@echo off
REM ═══════════════════════════════════════════════════════════
REM Peet Edit Kit — Windows Installer
REM Double-click ไฟล์นี้เพื่อติดตั้ง dependencies ทั้งหมด
REM ═══════════════════════════════════════════════════════════

setlocal enabledelayedexpansion
chcp 65001 >nul 2>&1

echo.
echo ═══════════════════════════════════════════════════════
echo   Peet Edit Kit — Windows Installer
echo ═══════════════════════════════════════════════════════
echo.

REM Get kit directory
set "SCRIPT_DIR=%~dp0"
set "KIT_DIR=%SCRIPT_DIR%.."
cd /d "%KIT_DIR%"

echo [1/6] Checking system requirements...
echo.

REM Check Python
echo Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    python3 --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo Python not found!
        echo.
        echo Please install Python 3.10+ from:
        echo   https://www.python.org/downloads/
        echo.
        echo IMPORTANT: Check "Add Python to PATH" during install!
        echo.
        echo After installing Python, run this installer again.
        pause
        exit /b 1
    ) else (
        set "PY=python3"
    )
) else (
    set "PY=python"
)
%PY% --version
echo.

REM Check ffmpeg
echo [2/6] Checking ffmpeg...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo ffmpeg not found. Attempting install via winget...
    winget install --id Gyan.FFmpeg -e --accept-source-agreements >nul 2>&1
    if %errorlevel% neq 0 (
        echo.
        echo ffmpeg auto-install failed.
        echo Please install manually:
        echo   Option 1: winget install ffmpeg
        echo   Option 2: choco install ffmpeg
        echo   Option 3: Download from https://ffmpeg.org/download.html
        echo             and add to PATH
        echo.
        echo After installing ffmpeg, run this installer again.
        pause
        exit /b 1
    )
    echo ffmpeg installed via winget!
) else (
    ffmpeg -version 2>&1 | findstr /i "version"
)
echo.

REM Check/install pip
echo [3/6] Checking pip...
%PY% -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing pip...
    %PY% -m ensurepip --upgrade
)
%PY% -m pip --version
echo.

REM Install Python dependencies
echo [4/6] Installing Python packages...
echo This may take several minutes for first-time setup...
echo.

%PY% -m pip install --upgrade pip

%PY% -m pip install ^
    whisper-timestamped ^
    yt-dlp ^
    rembg ^
    onnxruntime ^
    Pillow ^
    librosa ^
    soundfile ^
    opencv-python-headless ^
    requests ^
    numpy

if %errorlevel% neq 0 (
    echo.
    echo Some packages failed to install. Check errors above.
    echo You may need to install Visual C++ Build Tools:
    echo   https://visualstudio.microsoft.com/visual-cpp-build-tools/
    echo.
)

echo.
echo Python packages installed!
echo.

REM Pre-download Whisper model
echo [5/6] Pre-downloading Whisper model (large-v3)...
echo This is ~3GB and needed for Thai transcription.
echo Press any key to download now, or close this window to skip.
pause

%PY% -c "import whisper_timestamped as whisper; print('Downloading...'); whisper.load_model('large-v3'); print('Done!')" 2>nul
if %errorlevel% neq 0 (
    echo Model download skipped — will download on first use
)

REM Verify installation
echo.
echo [6/6] Verifying installation...
echo.

set "ALL_OK=1"

echo System tools:
where python >nul 2>&1 && (echo   [OK] python) || (echo   [FAIL] python & set "ALL_OK=0")
where ffmpeg >nul 2>&1 && (echo   [OK] ffmpeg) || (echo   [FAIL] ffmpeg & set "ALL_OK=0")
where ffprobe >nul 2>&1 && (echo   [OK] ffprobe) || (echo   [FAIL] ffprobe & set "ALL_OK=0")

echo.
echo Python packages:
%PY% -c "import whisper_timestamped" 2>nul && (echo   [OK] whisper_timestamped) || (echo   [FAIL] whisper_timestamped & set "ALL_OK=0")
%PY% -c "import yt_dlp" 2>nul && (echo   [OK] yt_dlp) || (echo   [FAIL] yt_dlp & set "ALL_OK=0")
%PY% -c "import rembg" 2>nul && (echo   [OK] rembg) || (echo   [FAIL] rembg & set "ALL_OK=0")
%PY% -c "from PIL import Image" 2>nul && (echo   [OK] Pillow) || (echo   [FAIL] Pillow & set "ALL_OK=0")
%PY% -c "import librosa" 2>nul && (echo   [OK] librosa) || (echo   [FAIL] librosa & set "ALL_OK=0")
%PY% -c "import soundfile" 2>nul && (echo   [OK] soundfile) || (echo   [FAIL] soundfile & set "ALL_OK=0")
%PY% -c "import cv2" 2>nul && (echo   [OK] opencv) || (echo   [FAIL] opencv & set "ALL_OK=0")
%PY% -c "import numpy" 2>nul && (echo   [OK] numpy) || (echo   [FAIL] numpy & set "ALL_OK=0")
%PY% -c "import requests" 2>nul && (echo   [OK] requests) || (echo   [FAIL] requests & set "ALL_OK=0")

echo.
if "%ALL_OK%"=="1" (
    echo ═══════════════════════════════════════════════════════
    echo   Installation complete! All dependencies ready.
    echo ═══════════════════════════════════════════════════════
) else (
    echo ═══════════════════════════════════════════════════════
    echo   Some packages missing. Check errors above.
    echo ═══════════════════════════════════════════════════════
)

echo.
echo Kit location: %KIT_DIR%
echo.
echo Quick start:
echo   1. Open your AI agent (Claude Code, Codex, etc.)
echo   2. Point it to: %KIT_DIR%
echo   3. Ask: '/peet-transcribe my_video.mp4'
echo.
echo Read the manual: docs\USER_MANUAL.md
echo.

pause
