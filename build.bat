@echo off
echo Building Smart File Renamer...

REM Clean previous build
rmdir /s /q build dist

REM Run PyInstaller
poetry run pyinstaller --noconsole --onefile ^
    --name "SmartFileRenamer" ^
    --add-data "src;src" ^
    --clean ^
    src/main.py

echo Build Complete! Executable is in dist/SmartFileRenamer.exe
pause
