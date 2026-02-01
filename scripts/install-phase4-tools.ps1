# Phase IV Tools Installation Script for Windows
# This script installs Docker, Minikube, kubectl, and Helm

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Phase IV - Kubernetes Tools Installation" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check if running as Administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator" -ForegroundColor Red
    Write-Host "Right-click PowerShell and select 'Run as Administrator'" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Running as Administrator" -ForegroundColor Green
Write-Host ""

# Install Chocolatey if not present
Write-Host "Checking Chocolatey installation..." -ForegroundColor Cyan
if (-not (Get-Command choco -ErrorAction SilentlyContinue)) {
    Write-Host "Installing Chocolatey package manager..." -ForegroundColor Yellow
    Set-ExecutionPolicy Bypass -Scope Process -Force
    [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
    Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
    Write-Host "✓ Chocolatey installed successfully" -ForegroundColor Green
} else {
    Write-Host "✓ Chocolatey already installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "Installing kubectl..." -ForegroundColor Cyan
choco install kubernetes-cli -y

Write-Host ""
Write-Host "Installing Helm..." -ForegroundColor Cyan
choco install kubernetes-helm -y

Write-Host ""
Write-Host "Installing Minikube..." -ForegroundColor Cyan
choco install minikube -y

Write-Host ""
Write-Host "✓ Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Install Docker Desktop from: https://www.docker.com/products/docker-desktop" -ForegroundColor White
Write-Host "2. Restart your terminal" -ForegroundColor White
Write-Host "3. Run: .\scripts\configure-minikube-docker.ps1" -ForegroundColor White
