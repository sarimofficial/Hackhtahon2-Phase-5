# Verify Monitoring Infrastructure
Write-Host "🔍 Verifying Monitoring Infrastructure" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

$PASSED = 0
$FAILED = 0

# Function to check test result
function Check-Result {
    param(
        [bool]$Success,
        [string]$Message
    )

    if ($Success) {
        Write-Host "✅ PASS: $Message" -ForegroundColor Green
        $script:PASSED++
    } else {
        Write-Host "❌ FAIL: $Message" -ForegroundColor Red
        $script:FAILED++
    }
}

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 1: Check monitoring namespace exists" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get namespace monitoring 2>&1 | Out-Null
    Check-Result -Success ($LASTEXITCODE -eq 0) -Message "Monitoring namespace exists"
} catch {
    Check-Result -Success $false -Message "Monitoring namespace exists"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 2: Check Prometheus pods are running" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
$prometheusPods = (kubectl get pods -n monitoring -l app.kubernetes.io/name=prometheus --field-selector=status.phase=Running --no-headers 2>$null | Measure-Object).Count
if ($prometheusPods -gt 0) {
    Check-Result -Success $true -Message "Prometheus pods running ($prometheusPods pods)"
} else {
    Check-Result -Success $false -Message "Prometheus pods not running"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 3: Check Grafana pod is running" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
$grafanaPods = (kubectl get pods -n monitoring -l app.kubernetes.io/name=grafana --field-selector=status.phase=Running --no-headers 2>$null | Measure-Object).Count
if ($grafanaPods -gt 0) {
    Check-Result -Success $true -Message "Grafana pod running"
} else {
    Check-Result -Success $false -Message "Grafana pod not running"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 4: Check Loki pod is running" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
$lokiPods = (kubectl get pods -n monitoring -l app.kubernetes.io/name=loki --field-selector=status.phase=Running --no-headers 2>$null | Measure-Object).Count
if ($lokiPods -gt 0) {
    Check-Result -Success $true -Message "Loki pod running"
} else {
    Check-Result -Success $false -Message "Loki pod not running"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 5: Check Prometheus service is accessible" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get svc prometheus-server -n monitoring 2>&1 | Out-Null
    Check-Result -Success ($LASTEXITCODE -eq 0) -Message "Prometheus service exists"
} catch {
    Check-Result -Success $false -Message "Prometheus service exists"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 6: Check Grafana service is accessible" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get svc grafana -n monitoring 2>&1 | Out-Null
    Check-Result -Success ($LASTEXITCODE -eq 0) -Message "Grafana service exists"
} catch {
    Check-Result -Success $false -Message "Grafana service exists"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 7: Check if todo namespace exists (for app services)" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get namespace todo 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Check-Result -Success $true -Message "Todo namespace exists"

        Write-Host ""
        Write-Host "Checking deployed services in todo namespace:" -ForegroundColor White
        $backendPods = (kubectl get pods -n todo -l app.kubernetes.io/name=backend --no-headers 2>$null | Measure-Object).Count
        $notificationPods = (kubectl get pods -n todo -l app.kubernetes.io/name=notification-service --no-headers 2>$null | Measure-Object).Count
        $recurringPods = (kubectl get pods -n todo -l app.kubernetes.io/name=recurring-service --no-headers 2>$null | Measure-Object).Count

        if ($backendPods -gt 0) {
            Write-Host "  ✓ Backend service deployed ($backendPods pods)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠ Backend service not deployed" -ForegroundColor Yellow
        }

        if ($notificationPods -gt 0) {
            Write-Host "  ✓ Notification service deployed ($notificationPods pods)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠ Notification service not deployed" -ForegroundColor Yellow
        }

        if ($recurringPods -gt 0) {
            Write-Host "  ✓ Recurring service deployed ($recurringPods pods)" -ForegroundColor Green
        } else {
            Write-Host "  ⚠ Recurring service not deployed" -ForegroundColor Yellow
        }
    } else {
        Check-Result -Success $false -Message "Todo namespace does not exist (deploy services first)"
    }
} catch {
    Check-Result -Success $false -Message "Todo namespace does not exist (deploy services first)"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 8: Check Prometheus targets (if services deployed)" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get namespace todo 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "Checking for pods with Prometheus scrape annotations..." -ForegroundColor White
        $podsJson = kubectl get pods -n todo -o json 2>$null | ConvertFrom-Json
        $annotatedPods = $podsJson.items | Where-Object { $_.metadata.annotations.'prometheus.io/scrape' -eq 'true' }

        if ($annotatedPods) {
            $count = ($annotatedPods | Measure-Object).Count
            Check-Result -Success $true -Message "Found $count pods with Prometheus scrape annotations"
            Write-Host ""
            Write-Host "Pods with scrape annotations:" -ForegroundColor White
            $annotatedPods | ForEach-Object { Write-Host "  - $($_.metadata.name)" -ForegroundColor White }
        } else {
            Check-Result -Success $false -Message "No pods with Prometheus scrape annotations found"
        }
    } else {
        Write-Host "⚠ Skipped: Todo namespace not found" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ Skipped: Todo namespace not found" -ForegroundColor Yellow
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 9: Check alert rules ConfigMap" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
try {
    kubectl get configmap prometheus-alerts -n monitoring 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        Check-Result -Success $true -Message "Alert rules ConfigMap exists"
        $alertFiles = (kubectl get configmap prometheus-alerts -n monitoring -o json 2>$null | ConvertFrom-Json).data.PSObject.Properties.Count
        Write-Host "  Alert rule files: $alertFiles" -ForegroundColor White
    } else {
        Check-Result -Success $false -Message "Alert rules ConfigMap not found"
    }
} catch {
    Check-Result -Success $false -Message "Alert rules ConfigMap not found"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "Test 10: Check persistent volumes" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
$pvcCount = (kubectl get pvc -n monitoring --no-headers 2>$null | Measure-Object).Count
$pvcBound = (kubectl get pvc -n monitoring --field-selector=status.phase=Bound --no-headers 2>$null | Measure-Object).Count

if ($pvcCount -gt 0) {
    if ($pvcBound -eq $pvcCount) {
        Check-Result -Success $true -Message "All PVCs bound ($pvcBound/$pvcCount)"
    } else {
        Check-Result -Success $false -Message "Some PVCs not bound ($pvcBound/$pvcCount)"
    }
} else {
    Check-Result -Success $false -Message "No PVCs found"
}
Write-Host ""

Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📊 Test Summary" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "Passed: $PASSED" -ForegroundColor Green
Write-Host "Failed: $FAILED" -ForegroundColor Red
Write-Host ""

if ($FAILED -eq 0) {
    Write-Host "✅ All tests passed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📋 Next Steps:" -ForegroundColor Cyan
    Write-Host "1. Port-forward Prometheus to access UI:" -ForegroundColor White
    Write-Host "   kubectl port-forward -n monitoring svc/prometheus-server 9090:80" -ForegroundColor White
    Write-Host ""
    Write-Host "2. Port-forward Grafana to access UI:" -ForegroundColor White
    Write-Host "   kubectl port-forward -n monitoring svc/grafana 3000:80" -ForegroundColor White
    Write-Host "   Login: admin / admin" -ForegroundColor White
    Write-Host ""
    Write-Host "3. Import dashboards from k8s/monitoring/dashboards/" -ForegroundColor White
    Write-Host ""
    Write-Host "4. If services not deployed, deploy them:" -ForegroundColor White
    Write-Host "   .\deploy-all.ps1" -ForegroundColor White
    Write-Host ""
    exit 0
} else {
    Write-Host "❌ Some tests failed. Please check the output above." -ForegroundColor Red
    Write-Host ""
    Write-Host "🔍 Troubleshooting:" -ForegroundColor Cyan
    Write-Host "1. Check pod status: kubectl get pods -n monitoring" -ForegroundColor White
    Write-Host "2. Check pod logs: kubectl logs -n monitoring <pod-name>" -ForegroundColor White
    Write-Host "3. Check events: kubectl get events -n monitoring --sort-by='.lastTimestamp'" -ForegroundColor White
    Write-Host ""
    exit 1
}
