# Cleanup Minikube deployment
Write-Host "🧹 Cleaning up Minikube deployment..." -ForegroundColor Yellow
Write-Host ""

# Ask for confirmation
$confirmation = Read-Host "This will delete all services and the todo namespace. Continue? (y/N)"
if ($confirmation -ne 'y' -and $confirmation -ne 'Y') {
    Write-Host "Cleanup cancelled." -ForegroundColor Cyan
    exit 0
}

# Stop port forwards
Write-Host ""
Write-Host "🛑 Stopping port forwards..." -ForegroundColor Cyan
Get-Process | Where-Object {$_.ProcessName -eq "kubectl" -and $_.CommandLine -like "*port-forward*"} | Stop-Process -Force 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Port forwards stopped" -ForegroundColor Green
} else {
    Write-Host "ℹ️  No port forwards running" -ForegroundColor Gray
}

# Delete Helm releases
Write-Host ""
Write-Host "🗑️  Deleting Helm releases..." -ForegroundColor Cyan
$services = @("backend", "frontend", "notification-service", "recurring-service")
foreach ($service in $services) {
    helm uninstall $service -n todo 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Deleted $service" -ForegroundColor Green
    } else {
        Write-Host "ℹ️  $service release not found" -ForegroundColor Gray
    }
}

# Wait for resources to be deleted
Write-Host ""
Write-Host "⏳ Waiting for resources to be deleted..." -ForegroundColor Cyan
Start-Sleep -Seconds 10

# Delete namespace
Write-Host ""
Write-Host "🗑️  Deleting namespace..." -ForegroundColor Cyan
kubectl delete namespace todo --timeout=60s 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Namespace deleted" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Namespace already deleted" -ForegroundColor Gray
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Cleanup complete!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Minikube cluster is still running." -ForegroundColor Cyan
Write-Host ""
Write-Host "To stop Minikube:" -ForegroundColor Cyan
Write-Host "  minikube stop" -ForegroundColor White
Write-Host ""
Write-Host "To delete Minikube cluster completely:" -ForegroundColor Cyan
Write-Host "  minikube delete" -ForegroundColor White
Write-Host ""
Write-Host "To start fresh:" -ForegroundColor Cyan
Write-Host "  .\setup-minikube.ps1" -ForegroundColor White
Write-Host ""
