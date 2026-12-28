@echo off
setlocal EnableExtensions
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

set "REPO_ROOT=%~dp0"
if "%REPO_ROOT:~-1%"=="\" set "REPO_ROOT=%REPO_ROOT:~0,-1%"
set "VENV_PY=%REPO_ROOT%\.venv\Scripts\python.exe"

if not exist "%VENV_PY%" (
    echo ======================================================================
    echo ERROR: No se ha encontrado el entorno virtual del proyecto.
    echo Ruta esperada: %VENV_PY%
    echo Prepare el entorno con Python 3.12 antes de iniciar el gestor TEST.
    echo ======================================================================
    if not "%TFG_NO_PAUSE%"=="1" pause
    exit /b 2
)

pushd "%REPO_ROOT%" >nul
"%VENV_PY%" -m tfg.custodia.gestor %*
set "EXIT_CODE=%ERRORLEVEL%"
popd >nul

if not "%EXIT_CODE%"=="0" (
    echo.
    echo ======================================================================
    echo El gestor de custodia TEST finalizo con codigo de error %EXIT_CODE%.
    echo Revise el mensaje anterior. No se han abierto datos reales ni Google.
    echo ======================================================================
    if not "%TFG_NO_PAUSE%"=="1" pause
    exit /b %EXIT_CODE%
)

if "%~1"=="" (
    if not "%TFG_NO_PAUSE%"=="1" (
        echo.
        pause
    )
)
exit /b 0
