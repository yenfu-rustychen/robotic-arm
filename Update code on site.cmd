@echo off
rem Copies the four programs from the PlatformIO projects into the site (Components, 3.3 The code).
rem Run it after changing the firmware, then reload the page.
cd /d "%~dp0"
python update-code.py
pause
