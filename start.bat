@echo off
REM SQLite AI Agent Startup Script for Windows

echo 🤖 Starting SQLite AI Agent...
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8 or higher.
    pause
    exit /b 1
)

REM Check if Ollama is running
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Ollama is not running or not accessible at http://localhost:11434
    echo Please start Ollama first:
    echo   - Install: https://ollama.ai
    echo   - Run: ollama serve
    echo.
    pause
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo 🔄 Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo 📥 Installing dependencies...
python -m pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

REM Start the server
echo.
echo 🚀 Starting web server...
echo 📍 Open your browser at: http://localhost:8000
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn src.server:app --host 0.0.0.0 --port 8000 --reload

pause
