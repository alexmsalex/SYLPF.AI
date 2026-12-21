@echo off
REM ============================================================
REM  SYLPF - Interface desktop (visual estilo NariYume)
REM  Abrir sylpf_gui.py com o Python do .venv quando existir;
REM  caso contrario, usa o Python do sistema.
REM ============================================================
cd /d "%~dp0"

set "PYW=%~dp0.venv\Scripts\pythonw.exe"
if not exist "%PYW%" set "PYW=pythonw.exe"

start "" "%PYW%" "%~dp0sylpf_gui.py"
