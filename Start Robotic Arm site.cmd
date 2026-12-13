@echo off
rem Starts the Robotic Arm website at http://localhost:8080 and opens it in your browser.
rem Keep this window open while you read the site. Close it to stop the server.
cd /d "%~dp0"
start "" "http://localhost:8080/"
python serve.py 8080
