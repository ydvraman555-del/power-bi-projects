@echo off
REM ============================================
REM GITHUB ANALYTICS DASHBOARD
REM Daily Automated Pipeline Runner
REM ============================================

echo ========================================
echo GitHub Analytics Dashboard
echo Daily Pipeline Run
echo Date: %date% Time: %time%
echo ========================================

REM Step 1: Close Power BI to avoid file lock
echo.
echo [1/4] Closing Power BI if open...
taskkill /IM PBIDesktop.exe /F 2>nul
timeout /t 3 /nobreak >nul

REM Step 2: Navigate to project folder
echo [2/4] Navigating to project folder...
cd /d "%~dp0\.."

REM Step 3: Run Python pipeline
echo [3/4] Running data pipeline...
python main.py

REM Step 4: Check if successful
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Pipeline failed
    echo Check logs/pipeline.log for details
    echo %date% %time% PIPELINE FAILED >> logs\pipeline.log
    pause
    exit /b 1
)

REM Step 5: Wait for files to stabilize
echo [4/4] Pipeline complete waiting...
timeout /t 5 /nobreak >nul

echo.
echo ========================================
echo SUCCESS! Pipeline completed
echo Date: %date% Time: %time%
echo BigQuery updated with fresh data
echo Power BI will refresh next time opened
echo ========================================

REM Optional: Auto open Power BI dashboard
REM Uncomment line below and update path
REM start "" "powerbi\github_dashboard.pbix"

exit /b 0
