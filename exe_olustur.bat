@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller || goto hata
py -m PyInstaller --noconfirm --onefile --windowed --name ReflexLab main.py || goto hata
echo.
echo Hazir: dist\ReflexLab.exe
pause
exit /b 0
:hata
echo.
echo Bir hata olustu. Yukaridaki mesaji kontrol edin.
pause
exit /b 1
