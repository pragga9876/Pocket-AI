@echo off
setlocal EnableExtensions

set "USB_ROOT=%~dp0"
if "%USB_ROOT:~-1%"=="\" set "USB_ROOT=%USB_ROOT:~0,-1%"
set "TUTOR_PORT=8420"
set "TUTOR_URL=http://127.0.0.1:8420"
set "TEMP=%USB_ROOT%\data\tmp"
set "TMP=%USB_ROOT%\data\tmp"
set "TMPDIR=%USB_ROOT%\data\tmp"
set "XDG_CACHE_HOME=%USB_ROOT%\data\cache"
set "XDG_DATA_HOME=%USB_ROOT%\data"
set "HF_HOME=%USB_ROOT%\models\embeddings\huggingface"
set "HF_HUB_CACHE=%USB_ROOT%\models\embeddings\hub"
set "HF_ASSETS_CACHE=%USB_ROOT%\models\embeddings\assets"
set "FASTEMBED_CACHE_PATH=%USB_ROOT%\models\embeddings"
set "TORCH_HOME=%USB_ROOT%\data\cache\torch"
set "PYTHONPYCACHEPREFIX=%USB_ROOT%\data\cache\pycache"
set "PYTHONDONTWRITEBYTECODE=1"
set "PYTHONNOUSERSITE=1"
set "ANONYMIZED_TELEMETRY=False"
set "DO_NOT_TRACK=1"

for %%D in ("%USB_ROOT%\data\tmp" "%USB_ROOT%\data\logs" "%USB_ROOT%\data\cache\pycache" "%USB_ROOT%\models\embeddings" "%USB_ROOT%\study_materials" "%USB_ROOT%\vector_store") do (
  if not exist "%%~D" mkdir "%%~D"
)

if exist "%USB_ROOT%\bin\win-x64\python\python.exe" (
  set "PY_EXE=%USB_ROOT%\bin\win-x64\python\python.exe"
  goto python_ready
)
if exist "%USB_ROOT%\.venv\Scripts\python.exe" (
  call "%USB_ROOT%\.venv\Scripts\activate.bat"
  set "PY_EXE=%USB_ROOT%\.venv\Scripts\python.exe"
  goto python_ready
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 -c "import sys" >nul 2>nul
  if not errorlevel 1 (
    py -3 -m venv "%USB_ROOT%\.venv"
    if errorlevel 1 goto failed
    call "%USB_ROOT%\.venv\Scripts\activate.bat"
    set "PY_EXE=%USB_ROOT%\.venv\Scripts\python.exe"
    goto install_requirements
  )
)
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python 3 is required. Run setup_usb.py on a connected Windows PC or install Python 3.10+.
  goto failed
)
python -m venv "%USB_ROOT%\.venv"
if errorlevel 1 goto failed
call "%USB_ROOT%\.venv\Scripts\activate.bat"
set "PY_EXE=%USB_ROOT%\.venv\Scripts\python.exe"

:install_requirements
echo [INFO] Preparing the project Python environment...
"%PY_EXE%" -m pip install --disable-pip-version-check -r "%USB_ROOT%\backend\requirements.txt"
if errorlevel 1 goto failed

:python_ready
"%PY_EXE%" -c "import fastapi, uvicorn, fastembed, faiss, fitz, httpx, numpy, psutil, pypdf"
if errorlevel 1 (
  echo [INFO] Repairing missing backend dependencies...
  "%PY_EXE%" -m pip install --disable-pip-version-check -r "%USB_ROOT%\backend\requirements.txt"
  if errorlevel 1 goto failed
)

if not exist "%USB_ROOT%\bin\win-x64\llama-server.exe" (
  echo [WARN] llama-server is not staged in bin\win-x64. Add it or run: python setup_usb.py
)
dir /b "%USB_ROOT%\models\*.gguf" >nul 2>nul
if errorlevel 1 echo [WARN] No chat GGUF model found in models. Run: python setup_usb.py

echo [INFO] Starting backend at %TUTOR_URL%
start "" /B powershell -NoProfile -ExecutionPolicy Bypass -Command "$u='%TUTOR_URL%/api/health'; for($i=0;$i -lt 180;$i++){try{$r=Invoke-WebRequest -UseBasicParsing -Uri $u -TimeoutSec 2; if($r.StatusCode -eq 200){Start-Process '%TUTOR_URL%'; exit 0}}catch{}; Start-Sleep -Milliseconds 500}"
"%PY_EXE%" -B "%USB_ROOT%\backend\main.py"
exit /b %errorlevel%

:failed
echo [ERROR] Startup failed. Check the message above and data\logs\backend.log.
pause
exit /b 1
