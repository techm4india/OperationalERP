@echo off
echo ========================================
echo   OPERATIONAL ERP - STARTUP SCRIPT
echo ========================================
echo.

echo [1/3] Starting Backend (Django)...
start "ERP Backend" cmd /k "cd C:\final-repo\OperationalERP\backend && python manage.py runserver"
timeout /t 5 /nobreak >nul

echo [2/3] Starting Frontend (React)...
start "ERP Frontend" cmd /k "cd C:\final-repo\OperationalERP\erp-frontend && npm run dev"
timeout /t 3 /nobreak >nul

echo [3/3] Opening Browser...
timeout /t 5 /nobreak >nul
start http://localhost:3002

echo.
echo ========================================
echo   ERP IS STARTING!
echo ========================================
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3002
echo.
echo Press any key to close this window...
echo (Backend and Frontend will keep running)
pause >nul
