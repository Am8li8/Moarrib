@echo off
setlocal
rem Moarrib browser extension setup - Malek ElMasry (Am8li8)
rem Runs install_extension.ps1: opens the install guide in the user's default browser,
rem opens this folder in Explorer, and copies the extensions-page address to the clipboard.
rem If PowerShell is blocked by policy, falls back to opening the folder and the guide directly.
powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0install_extension.ps1"
if not errorlevel 1 goto :done

start "" explorer "%~dp0."
start "" "%~dp0install_guide.html"

:done
endlocal
exit /b 0
