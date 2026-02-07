# Upgrade a service in Minikube
param(
    [Parameter(Mandatory=$true)]
    [string]$Service,

    [Parameter(Mandatory=$false)]
    [string]$ImageTag = "latest"
)

Write-Host "🔄 Upgrading $Service to $ImageTag..." -ForegroundColor Green

# Check if service directory exists
$serviceDir = $null
if (Test-Path ".\$Service") {
    $serviceDir = ".\$Service"
} elseif (Test-Path ".\services\$Service") {
    $serviceDir = ".\services\$Service"
} else {
    Write-Host "❌ Service directory not found: .\$Service or .\services\$Service" -ForegroundColor Red
    exit 1
}

# Build Docker image
Write-Host ""
Write-Host "🏗️  Building Docker image..." -ForegroundColor Cyan
docker build -t "${Service}:${ImageTag}" $serviceDir

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Docker build failed" -ForegroundColor Red
    exit 1
}

# Load image to Minikube
Write-Host ""
Write-Host "📦 Loading image to Minikube..." -ForegroundColor Cyan
minikube image load "${Service}:${ImageTag}"

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Failed to load image to Minikube" -ForegroundColor Red
    exit 1
}

# Upgrade Helm release
Write-Host ""
Write-Host "⬆️  Upgrading Helm release..." -ForegroundColor Cyan
helm upgrade $Service ".\k8s\charts\$Service" `
  --set image.tag=$ImageTag `
  --set image.pullPolicy=Never `
  -n todo

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Helm upgrade failed" -ForegroundColor Red
    exit 1
}

# Watch rollout
Write-Host ""
Write-Host "👀 Watching rollout status..." -ForegroundColor Cyan
kubectl rollout status deployment/$Service -n todo --timeout=180s

# Verify pods
Write-Host ""
Write-Host "✅ Verifying new pods..." -ForegroundColor Cyan
kubectl get pods -n todo -l app.kubernetes.io/name=$Service

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Upgrade complete!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "View Helm history:" -ForegroundColor Cyan
Write-Host "  helm history $Service -n todo" -ForegroundColor White
Write-Host ""
Write-Host "Rollback if needed:" -ForegroundColor Cyan
Write-Host "  helm rollback $Service -n todo" -ForegroundColor White
Write-Host ""
