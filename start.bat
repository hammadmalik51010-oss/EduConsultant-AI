@echo off
setlocal
title EduConsult AI Launcher
cd /d "%~dp0"

echo ==========================================
echo          EduConsult AI - Launcher
echo ==========================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set "PYTHON=py"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo Python was not found.
        echo Please install Python 3.10 or newer from https://www.python.org/downloads/
        echo During installation, enable "Add Python to PATH".
        pause
        exit /b 1
    )
    set "PYTHON=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo Creating the project environment...
    %PYTHON% -m venv .venv
    if errorlevel 1 goto error
)

echo Activating project environment...
call ".venv\Scripts\activate.bat"
if errorlevel 1 goto error

echo Installing or checking required packages...
python -m pip install --upgrade pip
if errorlevel 1 goto error
pip install -r requirements.txt
if errorlevel 1 goto error

if not exist ".env" (
    copy ".env.example" ".env" >nul
    echo.
    echo Created .env from .env.example.
    echo To enable AI features, add your Gemini API key to the .env file.
    echo You can do this now in Notepad, then close Notepad and continue.
    echo.
    set /p "ADD_KEY=Open .env in Notepad now? (Y/N): "
    if /I "%ADD_KEY%"=="Y" notepad ".env"
)

findstr /C:"GEMINI_API_KEY=your_gemini_api_key_here" ".env" >nul
if not errorlevel 1 (
    echo Your Gemini API key is still the placeholder.
    echo Opening .env so you can add your new key.
    notepad ".env"
)

echo.
echo Starting EduConsult AI...
echo Your browser will open at http://localhost:8501
echo Keep this window open while using the application.
echo To stop the app, press CTRL+C in this window.
echo.
python -m streamlit run app.py
if errorlevel 1 goto error
goto end

:error
echo.
echo Something went wrong while preparing or starting EduConsult AI.
echo Check that Python 3.10+ is installed and that you have an internet connection.
pause
exit /b 1

:end
pause
endlocal
