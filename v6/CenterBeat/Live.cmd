@echo off
cd /d "%~dp0"
"%USERPROFILE%\AppData\Local\Python\pythoncore-3.14-64\python.exe" -B main.py --live
if errorlevel 1 pause
