@echo off
REM 🎨 Operational ERP - Frontend Dashboard Setup Script (Windows)
REM Quick setup for Phase 4 Dashboard

echo 🎨 Setting up Operational ERP Dashboard...
echo.

REM Check Node.js
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js is not installed. Please install Node.js 18+ first.
    exit /b 1
)

echo ✅ Node.js found
node --version
echo.

REM Install dependencies
echo 📦 Installing dependencies...
call npm install

if %ERRORLEVEL% NEQ 0 (
    echo ❌ Failed to install dependencies
    exit /b 1
)

echo ✅ Dependencies installed
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo 📝 Creating .env file...
    (
        echo # Backend API URL
        echo VITE_API_URL=http://localhost:8000/api
        echo.
        echo # Environment
        echo NODE_ENV=development
    ) > .env
    echo ✅ .env file created
) else (
    echo ✅ .env file already exists
)

echo.
echo 🎉 Setup complete!
echo.
echo 📋 Next steps:
echo    1. Make sure Django backend is running on http://localhost:8000
echo    2. Run: npm run dev
echo    3. Open: http://localhost:3001
echo    4. Demo Login:
echo       - CEO: admin / admin123
echo       - Operations: production / production123
echo       - Store: store / store123
echo.
echo 🚀 Ready to launch!
pause
