# Deploy all services to Minikube
Write-Host "🚀 Deploying all services to Minikube..." -ForegroundColor Green

# Check if namespace exists
$namespace = kubectl get namespace todo 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Namespace 'todo' not found. Run setup-minikube.ps1 first." -ForegroundColor Red
    exit 1
}

# Check if Dapr components directory exists
if (!(Test-Path "k8s/dapr-components")) {
    Write-Host "⚠️  Warning: k8s/dapr-components directory not found. Skipping Dapr components deployment." -ForegroundColor Yellow
} else {
    # Deploy Dapr components
    Write-Host ""
    Write-Host "📦 Deploying Dapr components..." -ForegroundColor Cyan
    kubectl apply -f k8s/dapr-components/ -n todo
}

# Deploy backend
Write-Host ""
Write-Host "📦 Deploying backend..." -ForegroundColor Cyan
helm install backend ./k8s/charts/backend -n todo `
  --set image.pullPolicy=Never `
  --set image.tag=latest

# Deploy frontend
Write-Host ""
Write-Host "📦 Deploying frontend..." -ForegroundColor Cyan
helm install frontend ./k8s/charts/frontend -n todo `
  --set image.pullPolicy=Never `
  --set image.tag=latest

# Deploy notification-service
Write-Host ""
Write-Host "📦 Deploying notification-service..." -ForegroundColor Cyan
helm install notification-service ./k8s/charts/notification-service -n todo `
  --set image.pullPolicy=Never `
  --set image.tag=latest

# Deploy recurring-service
Write-Host ""
Write-Host "📦 Deploying recurring-service..." -ForegroundColor Cyan
helm install recurring-service ./k8s/charts/recurring-service -n todo `
  --set image.pullPolicy=Never `
  --set image.tag=latest

# Wait for pods to be ready
Write-Host ""
Write-Host "⏳ Waiting for pods to be ready (this may take a few minutes)..." -ForegroundColor Cyan
Start-Sleep -Seconds 60

# Verify deployment
Write-Host ""
Write-Host "✅ Verifying deployment..." -ForegroundColor Cyan
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Helm Releases:" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
helm list -n todo
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Pods:" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
kubectl get pods -n todo
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Services:" -ForegroundColor White
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
kubectl get svc -n todo
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Deployment complete!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "To access services locally, run:" -ForegroundColor Cyan
Write-Host "  .\port-forward.ps1" -ForegroundColor White
Write-Host ""
Write-Host "Or manually:" -ForegroundColor Cyan
Write-Host "  kubectl port-forward svc/backend 8000:8000 -n todo" -ForegroundColor White
Write-Host "  kubectl port-forward svc/frontend 3000:3000 -n todo" -ForegroundColor White
Write-Host ""
