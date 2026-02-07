# Setup port forwarding to Minikube services
Write-Host "🌐 Setting up port forwarding to Minikube services..." -ForegroundColor Green

# Kill existing port forwards
Write-Host "🛑 Stopping any existing port forwards..." -ForegroundColor Cyan
Get-Process | Where-Object {$_.ProcessName -eq "kubectl" -and $_.CommandLine -like "*port-forward*"} | Stop-Process -Force 2>$null
Start-Sleep -Seconds 2

# Check if services exist
$backend = kubectl get svc backend -n todo 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Backend service not found. Deploy services first with .\deploy-all.ps1" -ForegroundColor Red
    exit 1
}

# Forward backend
Write-Host ""
Write-Host "📡 Forwarding backend (localhost:8000)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "kubectl" -ArgumentList "port-forward","svc/backend","8000:8000","-n","todo"

# Forward frontend
Write-Host "📡 Forwarding frontend (localhost:3000)..." -ForegroundColor Cyan
Start-Process -NoNewWindow -FilePath "kubectl" -ArgumentList "port-forward","svc/frontend","3000:3000","-n","todo"

# Wait for port forwards to establish
Write-Host ""
Write-Host "⏳ Waiting for connections to establish..." -ForegroundColor Cyan
Start-Sleep -Seconds 5

# Test backend connection
Write-Host ""
Write-Host "🔍 Testing backend connection..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5 -ErrorAction Stop
    Write-Host "✅ Backend is accessible at http://localhost:8000" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Backend health check failed (service may still be starting)" -ForegroundColor Yellow
}

# Display access information
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Port forwarding active!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Access services at:" -ForegroundColor Cyan
Write-Host "  Backend:  http://localhost:8000" -ForegroundColor White
Write-Host "  Frontend: http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Test backend health:" -ForegroundColor Cyan
Write-Host "  curl http://localhost:8000/health" -ForegroundColor White
Write-Host ""
Write-Host "View backend API docs:" -ForegroundColor Cyan
Write-Host "  Start-Process http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Port forwarding is running in the background." -ForegroundColor Cyan
Write-Host "To stop port forwarding:" -ForegroundColor Cyan
Write-Host "  Get-Process kubectl | Where-Object {`$_.CommandLine -like '*port-forward*'} | Stop-Process" -ForegroundColor White
Write-Host ""
