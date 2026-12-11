@echo off
cd /d "%~dp0"
rem G8b update: frames 846-890 (dusk light) and 1891-1964 (wheel swap camera) changed, delete the old ones so RENDER.bat redraws them
for /L %%i in (846,1,890) do call :del %%i
for /L %%i in (1891,1,1964) do call :del %%i
if exist ..\Rendered\jagger-scratch_v2_G8.mp4 ren ..\Rendered\jagger-scratch_v2_G8.mp4 jagger-scratch_v2_G8_lama.mp4
echo Frame lama sudah dihapus. Sekarang jalankan RENDER.bat lagi.
pause
exit /b
:del
set n=000%1
set n=%n:~-4%
if exist frames_v2_G8\f%n%.jpg del frames_v2_G8\f%n%.jpg
exit /b
