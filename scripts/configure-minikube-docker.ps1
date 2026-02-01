# Minikube Docker Driver Configuration Script

Write-Host "Configuring Minikube to use Docker..." -ForegroundColor Cyan

minikube config set driver docker
minikube config set cpus 4
minikube config set memory 8192

Write-Host "✓ Configuration complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Start Minikube with: minikube start" -ForegroundColor Yellow
