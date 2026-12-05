@echo off
cd /d "%~dp0"
py -3 app.py
if errorlevel 1 (
  echo No se pudo abrir. Instala Python 3 con tkinter y SWI-Prolog.
  pause
)
