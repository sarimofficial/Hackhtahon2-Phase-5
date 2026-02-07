# Deploy Monitoring Infrastructure to Kubernetes
Write-Host "🚀 Deploying Monitoring Infrastructure to Kubernetes" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Check prerequisites
Write-Host "📋 Checking prerequisites..." -ForegroundColor Cyan

# Check if kubectl is available
if (-not (Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Host "❌ kubectl not found. Please install kubectl first." -ForegroundColor Red
    exit 1
}
Write-Host "✅ kubectl found" -ForegroundColor Green

# Check if helm is available
if (-not (Get-Command helm -ErrorAction SilentlyContinue)) {
    Write-Host "❌ helm not found. Please install Helm v4.1.0+ first." -ForegroundColor Red
    exit 1
}
Write-Host "✅ helm found" -ForegroundColor Green

# Check if Kubernetes cluster is accessible
try {
    kubectl cluster-info 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) { throw }
    Write-Host "✅ Kubernetes cluster accessible" -ForegroundColor Green
} catch {
    Write-Host "❌ Kubernetes cluster not accessible. Please start Minikube first:" -ForegroundColor Red
    Write-Host "   minikube start --cpus=4 --memory=8192" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 1: Create monitoring namespace" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
Write-Host "✅ Namespace 'monitoring' ready" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 2: Add Helm repositories" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

Write-Host "Adding prometheus-community repository..."
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
Write-Host "Adding grafana repository..."
helm repo add grafana https://grafana.github.io/helm-charts
Write-Host "Updating repositories..."
helm repo update
Write-Host "✅ Helm repositories added and updated" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 3: Deploy Prometheus" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Create Prometheus values file
$prometheusValues = @"
server:
  retention: 30d
  persistentVolume:
    enabled: true
    size: 10Gi
  resources:
    requests:
      cpu: 500m
      memory: 512Mi
    limits:
      cpu: 1000m
      memory: 1Gi

alertmanager:
  enabled: true
  persistentVolume:
    enabled: true
    size: 2Gi

serverFiles:
  prometheus.yml:
    scrape_configs:
      - job_name: 'kubernetes-pods'
        kubernetes_sd_configs:
          - role: pod
        relabel_configs:
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
            action: keep
            regex: true
          - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_path]
            action: replace
            target_label: __metrics_path__
            regex: (.+)
          - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
            action: replace
            regex: ([^:]+)(?::\d+)?;(\d+)
            replacement: `$1:`$2
            target_label: __address__
          - source_labels: [__meta_kubernetes_pod_label_app_kubernetes_io_name]
            action: replace
            target_label: service
          - source_labels: [__meta_kubernetes_pod_name]
            action: replace
            target_label: instance
          - source_labels: [__meta_kubernetes_namespace]
            action: replace
            target_label: namespace
"@

$prometheusValues | Out-File -FilePath "$env:TEMP\prometheus-values.yaml" -Encoding UTF8

helm upgrade --install prometheus prometheus-community/prometheus `
  --namespace monitoring `
  --values "$env:TEMP\prometheus-values.yaml" `
  --wait `
  --timeout 5m

Write-Host "✅ Prometheus deployed" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 4: Deploy Grafana" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Create Grafana values file
$grafanaValues = @"
adminPassword: admin

datasources:
  datasources.yaml:
    apiVersion: 1
    datasources:
      - name: Prometheus
        type: prometheus
        url: http://prometheus-server.monitoring.svc.cluster.local
        access: proxy
        isDefault: true
      - name: Loki
        type: loki
        url: http://loki.monitoring.svc.cluster.local:3100
        access: proxy

persistence:
  enabled: true
  size: 5Gi

resources:
  requests:
    cpu: 250m
    memory: 256Mi
  limits:
    cpu: 500m
    memory: 512Mi
"@

$grafanaValues | Out-File -FilePath "$env:TEMP\grafana-values.yaml" -Encoding UTF8

helm upgrade --install grafana grafana/grafana `
  --namespace monitoring `
  --values "$env:TEMP\grafana-values.yaml" `
  --wait `
  --timeout 5m

Write-Host "✅ Grafana deployed" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 5: Deploy Loki" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Create Loki values file
$lokiValues = @"
loki:
  auth_enabled: false
  commonConfig:
    replication_factor: 1
  storage:
    type: 'filesystem'
  schemaConfig:
    configs:
      - from: 2024-01-01
        store: tsdb
        object_store: filesystem
        schema: v13
        index:
          prefix: index_
          period: 24h

singleBinary:
  replicas: 1
  persistence:
    enabled: true
    size: 10Gi
  resources:
    requests:
      cpu: 250m
      memory: 256Mi
    limits:
      cpu: 500m
      memory: 512Mi

monitoring:
  selfMonitoring:
    enabled: false
  lokiCanary:
    enabled: false

test:
  enabled: false
"@

$lokiValues | Out-File -FilePath "$env:TEMP\loki-values.yaml" -Encoding UTF8

helm upgrade --install loki grafana/loki `
  --namespace monitoring `
  --values "$env:TEMP\loki-values.yaml" `
  --wait `
  --timeout 5m

Write-Host "✅ Loki deployed" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 6: Configure Alert Rules" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

# Create ConfigMap from alert rules
if (Test-Path "k8s\monitoring\alerts") {
    kubectl create configmap prometheus-alerts `
      --from-file=k8s/monitoring/alerts/ `
      --namespace monitoring `
      --dry-run=client -o yaml | kubectl apply -f -
    Write-Host "✅ Alert rules configured" -ForegroundColor Green
} else {
    Write-Host "⚠️  Alert rules directory not found, skipping" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "📦 Step 7: Wait for all pods to be ready" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""

Write-Host "Waiting for Prometheus..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=prometheus -n monitoring --timeout=300s

Write-Host "Waiting for Grafana..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=grafana -n monitoring --timeout=300s

Write-Host "Waiting for Loki..."
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=loki -n monitoring --timeout=300s

Write-Host "✅ All monitoring pods are ready" -ForegroundColor Green

Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host "✅ Monitoring Infrastructure Deployed Successfully!" -ForegroundColor Green
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Gray
Write-Host ""
Write-Host "📊 Access URLs (after port-forwarding):" -ForegroundColor Cyan
Write-Host ""
Write-Host "Prometheus:" -ForegroundColor Yellow
Write-Host "  kubectl port-forward -n monitoring svc/prometheus-server 9090:80" -ForegroundColor White
Write-Host "  http://localhost:9090" -ForegroundColor White
Write-Host ""
Write-Host "Grafana:" -ForegroundColor Yellow
Write-Host "  kubectl port-forward -n monitoring svc/grafana 3000:80" -ForegroundColor White
Write-Host "  http://localhost:3000" -ForegroundColor White
Write-Host "  Username: admin" -ForegroundColor White
Write-Host "  Password: admin" -ForegroundColor White
Write-Host ""
Write-Host "AlertManager:" -ForegroundColor Yellow
Write-Host "  kubectl port-forward -n monitoring svc/prometheus-alertmanager 9093:80" -ForegroundColor White
Write-Host "  http://localhost:9093" -ForegroundColor White
Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host "1. Port-forward Grafana and import dashboards from k8s/monitoring/dashboards/" -ForegroundColor White
Write-Host "2. Deploy your application services to 'todo' namespace" -ForegroundColor White
Write-Host "3. Verify metrics are being collected in Prometheus" -ForegroundColor White
Write-Host "4. Test correlation ID propagation across services" -ForegroundColor White
Write-Host ""
Write-Host "🔍 Check deployment status:" -ForegroundColor Cyan
Write-Host "  kubectl get pods -n monitoring" -ForegroundColor White
Write-Host "  kubectl get svc -n monitoring" -ForegroundColor White
Write-Host ""
