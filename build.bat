@echo off
setlocal EnableDelayedExpansion

echo ====================================================
echo  Convert to MD Build Script
echo ====================================================

REM -- Check for Python (try common names)
set PYTHON=
for %%P in (python python3 py) do (
    if "!PYTHON!"=="" (
        where %%P >nul 2>&1
        if not errorlevel 1 set PYTHON=%%P
    )
)

REM -- Also look in uv-managed location if nothing else found
if "!PYTHON!"=="" (
    if exist "%USERPROFILE%\.local\bin\python3.14.exe" (
        set PYTHON="%USERPROFILE%\.local\bin\python3.14.exe"
    )
)

if "!PYTHON!"=="" (
    echo ERROR: Python not found on PATH.
    echo Install Python 3.9-3.12 from https://www.python.org/downloads/
    echo and make sure to tick "Add to PATH" during setup.
    pause & exit /b 1
)

REM -- Check for uv (faster installs)
where uv >nul 2>&1
if not errorlevel 1 (
    set HAVE_UV=1
) else (
    set HAVE_UV=0
)

REM -- Create venv if it doesn't exist
if not exist "venv" (
    echo Creating virtual environment...
    if "!HAVE_UV!"=="1" (
        uv venv --python 3.12 venv
    ) else (
        !PYTHON! -m venv venv
    )
    if errorlevel 1 (
        echo ERROR: Could not create venv.
        pause & exit /b 1
    )
)

REM -- Install requirements
echo Installing requirements...
if "!HAVE_UV!"=="1" (
    uv pip install --python venv\Scripts\python.exe -r requirements.txt
) else (
    venv\Scripts\python.exe -m pip install --upgrade pip --quiet
    venv\Scripts\pip.exe install -r requirements.txt
)
if errorlevel 1 (
    echo ERROR: pip install failed.
    pause & exit /b 1
)

REM -- Get tkinterdnd2 path
for /f "delims=" %%i in ('venv\Scripts\python.exe -c "import tkinterdnd2, os; print(os.path.dirname(tkinterdnd2.__file__))"') do set DND_PATH=%%i
echo tkinterdnd2 path: !DND_PATH!

REM -- Build the exe
echo.
echo Building Convert to MD.exe (this may take 1-3 minutes)...
venv\Scripts\pyinstaller ^
    --onefile ^
    --windowed ^
    --name "Convert to MD" ^
    --collect-all markitdown ^
    --collect-binaries pymupdf --hidden-import=pymupdf --exclude-module pymupdf4llm --exclude-module pymupdf_layout --exclude-module matplotlib --exclude-module scipy --exclude-module networkx --exclude-module IPython --exclude-module pytest ^
    --collect-all winrt ^
    --hidden-import=winrt.windows.media.ocr ^
    --hidden-import=winrt.windows.graphics.imaging ^
    --hidden-import=winrt.windows.storage.streams ^
    --hidden-import=winrt.windows.globalization ^
    --hidden-import=winrt.windows.foundation ^
    --hidden-import=winrt.windows.foundation.collections ^
    --collect-all tkinterdnd2 ^
    --collect-all customtkinter ^
    --hidden-import=markitdown ^
    --hidden-import=tkinterdnd2 ^
    --hidden-import=customtkinter ^
    --hidden-import=PIL ^
    --hidden-import=pptx ^
    --hidden-import=docx ^
    --hidden-import=openpyxl ^
    --hidden-import=pandas ^
    --hidden-import=pdfminer ^
    --hidden-import=pdfminer.high_level ^
    --hidden-import=bs4 ^
    --add-data "!DND_PATH!;tkinterdnd2" ^
    main.py

if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller build failed. Check output above.
    pause & exit /b 1
)

echo.
echo ====================================================
echo  Build complete!
echo ====================================================
echo.

for %%f in ("dist\Convert to MD.exe") do echo  dist\Convert to MD.exe   (%%~zf bytes / ~!size_mb! MB)

pause
endlocal
