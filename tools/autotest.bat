@echo off
REM Double-clickable wrapper for tools\autotest.py.
REM Leave the game closed; the loop launches it itself, repeatedly.
cd /d "%~dp0.."
python tools\autotest.py %*
echo.
echo Loop finished with exit code %ERRORLEVEL%.
echo Artifacts: runs\   Log of every run: runs\<n>\summary.md
pause
