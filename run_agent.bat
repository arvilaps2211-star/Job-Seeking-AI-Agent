@echo off
echo Starting AI Job Agent...
cd /d "%~dp0"

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    pause
    exit /b 1
)

REM Install requirements
echo Installing dependencies...
pip install -r requirements.txt

REM Create missing data files
if not exist "backend\data" mkdir backend\data
echo Creating data files...

REM Create job_roles.json
echo { "roles": [{"id": "software_engineer", "name": "Software Engineer", "skills": ["python", "java", "sql"]}] } > backend\data\job_roles.json

REM Start server
echo 🚀 Starting server...
python main.py