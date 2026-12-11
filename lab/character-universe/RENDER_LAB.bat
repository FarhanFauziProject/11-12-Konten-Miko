@echo off
rem Character Lab stills on the laptop GPU (RTX 4050). Renders the same jobs as the cloud preview, then builds the sheets.
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is missing. Install the LTS version from nodejs.org, then run this again. & pause & exit /b)
where python >nul 2>nul || (echo Python is missing. Install Python 3 from python.org, then run this again. & pause & exit /b)
if not exist node_modules\playwright ( echo Installing the renderer, one time only... & call npm i playwright@1.49.1 )
python -c "import PIL, numpy" 2>nul || pip install pillow numpy
set OUT=laptop_render_%RANDOM%
echo Rendering silhouettes and lab stills into %OUT% ...
node shoot.mjs flat.html %OUT%\raw plans\sil.mjs --gpu
node shoot.mjs index.html %OUT%\raw plans\full.mjs --gpu
python compose.py %OUT%\raw %OUT%\sheets
echo.
echo Done: %OUT%\sheets
pause
