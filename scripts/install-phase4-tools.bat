@echo off
echo =========================================
echo Phase IV - Kubernetes Tools Installation
echo =========================================
echo.
echo This will install kubectl, Helm, and Minikube
echo.
echo Press any key to continue...
pause >nul

powershell.exe -ExecutionPolicy Bypass -File "%~dp0install-phase4-tools.ps1"
pause
