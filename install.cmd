from pathlib import Path

content = r'''@echo off
setlocal

cd /d "%~dp0"

set "VENV_DIR=.venv"
set "REQ_FILE=requirements.txt"
set "REQ_LOCK=.venv\requirements.installed.txt"

if not exist "%REQ_FILE%" (
	echo [ERROR] requirements.txt not found.
	exit /b 1
)

if not exist "%VENV_DIR%\Scripts\python.exe" (
	echo [INFO] Virtual environment not found. Creating .venv...
	py -3 -m venv "%VENV_DIR%"
	if errorlevel 1 (
		echo [WARN] py launcher failed. Trying python...
		python -m venv "%VENV_DIR%"
		if errorlevel 1 (
			echo [ERROR] Failed to create virtual environment.
			exit /b 1
		)
	)
) else (
	echo [INFO] Virtual environment already exists. Skipping creation.
)

if exist "%REQ_LOCK%" (
	fc /b "%REQ_FILE%" "%REQ_LOCK%" >nul
	if not errorlevel 1 (
		echo [INFO] requirements.txt was not changed. Skipping pip install.
		exit /b 0
	)
)

echo [INFO] requirements.txt changed or first install.
echo [INFO] Installing dependencies...

"%VENV_DIR%\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 (
	echo [ERROR] Failed to upgrade pip.
	exit /b 1
)

"%VENV_DIR%\Scripts\python.exe" -m pip install -r "%REQ_FILE%" --upgrade-strategy only-if-needed
if errorlevel 1 (
	echo [ERROR] Failed to install dependencies.
	exit /b 1
)

copy /y "%REQ_FILE%" "%REQ_LOCK%" >nul
if errorlevel 1 (
	echo [ERROR] Failed to save requirements lock file.
	exit /b 1
)

echo [OK] Installation completed.
exit /b 0
'''

path = Path("/mnt/data/install_simple.cmd")
path.write_text(content, encoding="ascii", newline="\r\n")
path.as_posix()
