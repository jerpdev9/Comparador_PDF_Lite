@echo off
REM Script de ejecución para Windows
cd /d "%~dp0"
python run.py
if errorlevel 1 (
    echo.
    echo Error al ejecutar la aplicacion.
    pause
)

