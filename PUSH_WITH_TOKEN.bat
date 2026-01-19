@echo off
echo ============================================
echo   PUSH TO GITHUB WITH TOKEN
echo ============================================
echo.
echo INSTRUCTIONS:
echo 1. Create token at: https://github.com/settings/tokens/new
echo 2. Check: repo + workflow
echo 3. Copy the token (starts with ghp_)
echo 4. Paste below when asked
echo.
echo ============================================
echo.

set /p TOKEN="Enter your GitHub Personal Access Token: "

echo.
echo Pushing to GitHub...
echo.

cd /d C:\final-repo\OperationalERP
git push https://Maheshthanniru:%TOKEN%@github.com/techm4india/OperationalERP.git main

echo.
echo ============================================
if %ERRORLEVEL% EQU 0 (
    echo SUCCESS! Code pushed to GitHub!
    echo.
    echo Next: Deploy to Vercel
    echo Go to: https://vercel.com
) else (
    echo FAILED! Check your token and try again.
    echo.
    echo Make sure you:
    echo - Created token at https://github.com/settings/tokens/new
    echo - Checked 'repo' and 'workflow' scopes
    echo - Copied the token correctly
)
echo ============================================
echo.
pause
