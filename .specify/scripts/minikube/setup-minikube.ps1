# Setup Minikube for Todo application
Write-Host "🚀 Setting up Minikube for Todo application..." -ForegroundColor Green

# Check prerequisites
Write-Host "📋 Checking prerequisites..." -ForegroundColor Cyan
$commands = @("docker", "kubectl", "helm", "dapr", "minikube")
foreach ($cmd in $commands) {
    if (!(Get-Command $cmd -ErrorAction SilentlyContinue)) {
        Write-Host "❌ $cmd not found. Please install $cmd first." -ForegroundColor Red
        exit 1
    }
}
Write-Host "✅ All prerequisites found" -ForegroundColor Green

# Start Minikube
Write-Host ""
Write-Host "📦 Starting Minikube cluster (4 CPUs, 8GB RAM)..." -ForegroundColor Cyan
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster
Write-Host ""
Write-Host "✅ Verifying cluster..." -ForegroundColor Cyan
kubectl get nodes

# Enable ingress addon
Write-Host ""
Write-Host "🌐 Enabling ingress addon..." -ForegroundColor Cyan
minikube addons enable ingress

# Wait for ingress controller
Write-Host ""
Write-Host "⏳ Waiting for ingress controller to be ready..." -ForegroundColor Cyan
Start-Sleep -Seconds 30

# Install Dapr
Write-Host ""
Write-Host "🎯 Installing Dapr control plane..." -ForegroundColor Cyan
dapr init -k

# Wait for Dapr
Write-Host ""
Write-Host "⏳ Waiting for Dapr control plane to be ready..." -ForegroundColor Cyan
Start-Sleep -Seconds 60

# Create namespace
Write-Host ""
Write-Host "📁 Creating todo namespace..." -ForegroundColor Cyan
kubectl create namespace todo 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "ℹ️  Namespace 'todo' already exists" -ForegroundColor Yellow
}

# Verify setup
Write-Host ""
Write-Host "✅ Verifying setup..." -ForegroundColor Cyan
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Minikube Status:" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
minikube status
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Dapr Control Plane:" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
kubectl get pods -n dapr-system
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Setup complete! Ready to deploy services." -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "  1. Deploy services: .\deploy-all.ps1" -ForegroundColor White
Write-Host "  2. Access services: .\port-forward.ps1" -ForegroundColor White
Write-Host ""
