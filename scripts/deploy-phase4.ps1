# Phase IV Deployment Automation Script
# This script automates the complete deployment process

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Phase IV - Todo Chatbot Deployment" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Stop"

# Function to check command exists
function Test-Command {
    param($Command)
    return [bool](Get-Command $Command -ErrorAction SilentlyContinue)
}

# Verify prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Cyan
$allPresent = $true

if (-not (Test-Command docker)) {
    Write-Host "✗ Docker not found" -ForegroundColor Red
    $allPresent = $false
} else {
    Write-Host "✓ Docker installed" -ForegroundColor Green
}

if (-not (Test-Command minikube)) {
    Write-Host "✗ Minikube not found" -ForegroundColor Red
    $allPresent = $false
} else {
    Write-Host "✓ Minikube installed" -ForegroundColor Green
}

if (-not (Test-Command kubectl)) {
    Write-Host "✗ kubectl not found" -ForegroundColor Red
    $allPresent = $false
} else {
    Write-Host "✓ kubectl installed" -ForegroundColor Green
}

if (-not (Test-Command helm)) {
    Write-Host "✗ Helm not found" -ForegroundColor Red
    $allPresent = $false
} else {
    Write-Host "✓ Helm installed" -ForegroundColor Green
}

if (-not $allPresent) {
    Write-Host ""
    Write-Host "ERROR: Missing required tools" -ForegroundColor Red
    Write-Host "Run: .\scripts\install-phase4-tools.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host ""
Write-Host "All prerequisites met!" -ForegroundColor Green
Write-Host ""

# Step 1: Start Minikube
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 1: Starting Minikube Cluster" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$minikubeStatus = minikube status 2>&1
if ($minikubeStatus -match "Running") {
    Write-Host "✓ Minikube is already running" -ForegroundColor Green
} else {
    Write-Host "Starting Minikube (this may take a few minutes)..." -ForegroundColor Yellow
    minikube start --driver=docker --cpus=4 --memory=8192

    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Minikube started successfully" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to start Minikube" -ForegroundColor Red
        exit 1
    }
}

Write-Host ""

# Enable addons
Write-Host "Enabling Minikube addons..." -ForegroundColor Yellow
minikube addons enable ingress
minikube addons enable dashboard
minikube addons enable metrics-server

Write-Host "✓ Addons enabled" -ForegroundColor Green
Write-Host ""

# Step 2: Build Docker images
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 2: Building Docker Images" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Building frontend image..." -ForegroundColor Yellow
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Frontend image built" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend build failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Building backend image..." -ForegroundColor Yellow
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Backend image built" -ForegroundColor Green
} else {
    Write-Host "✗ Backend build failed" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Verify image sizes
Write-Host "Verifying image sizes..." -ForegroundColor Yellow
$frontendSize = docker images todo-frontend:latest --format "{{.Size}}"
$backendSize = docker images todo-backend:latest --format "{{.Size}}"

Write-Host "Frontend: $frontendSize (target: < 200MB)" -ForegroundColor White
Write-Host "Backend: $backendSize (target: < 150MB)" -ForegroundColor White
Write-Host ""

# Step 3: Load images into Minikube
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 3: Loading Images into Minikube" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Loading frontend image..." -ForegroundColor Yellow
minikube image load todo-frontend:latest

Write-Host "Loading backend image..." -ForegroundColor Yellow
minikube image load todo-backend:latest

Write-Host "✓ Images loaded into Minikube" -ForegroundColor Green
Write-Host ""

# Step 4: Create secrets
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 4: Creating Kubernetes Secrets" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "You need to provide the following secrets:" -ForegroundColor Yellow
Write-Host ""

$cohereKey = Read-Host "COHERE_API_KEY" -AsSecureString
$authSecret = Read-Host "BETTER_AUTH_SECRET" -AsSecureString
$dbUrl = Read-Host "DATABASE_URL" -AsSecureString

# Convert SecureString to plain text for kubectl
$cohereKeyPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($cohereKey))
$authSecretPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($authSecret))
$dbUrlPlain = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($dbUrl))

Write-Host ""
Write-Host "Creating Kubernetes secret..." -ForegroundColor Yellow

kubectl create secret generic todo-backend-secrets `
    --from-literal=COHERE_API_KEY="$cohereKeyPlain" `
    --from-literal=BETTER_AUTH_SECRET="$authSecretPlain" `
    --from-literal=DATABASE_URL="$dbUrlPlain"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Secrets created" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to create secrets" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Step 5: Deploy backend
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 5: Deploying Backend" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Installing backend Helm chart..." -ForegroundColor Yellow
helm install todo-backend ./charts/backend

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Backend deployed" -ForegroundColor Green
} else {
    Write-Host "✗ Backend deployment failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Waiting for backend pods to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-backend --timeout=120s

Write-Host "✓ Backend pods are ready" -ForegroundColor Green
Write-Host ""

# Step 6: Deploy frontend
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 6: Deploying Frontend" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Installing frontend Helm chart..." -ForegroundColor Yellow
helm install todo-frontend ./charts/frontend

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Frontend deployed" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend deployment failed" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Waiting for frontend pods to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-frontend --timeout=120s

Write-Host "✓ Frontend pods are ready" -ForegroundColor Green
Write-Host ""

# Step 7: Verify deployment
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Step 7: Verifying Deployment" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Pods:" -ForegroundColor Yellow
kubectl get pods

Write-Host ""
Write-Host "Services:" -ForegroundColor Yellow
kubectl get svc

Write-Host ""
Write-Host "=========================================" -ForegroundColor Green
Write-Host "✓ Deployment Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Green
Write-Host ""

Write-Host "Access the application:" -ForegroundColor Cyan
Write-Host ""
Write-Host "Option 1: Port Forward" -ForegroundColor Yellow
Write-Host "  kubectl port-forward svc/todo-frontend 3000:3000" -ForegroundColor White
Write-Host "  Then open: http://localhost:3000" -ForegroundColor White
Write-Host ""
Write-Host "Option 2: Minikube Service" -ForegroundColor Yellow
Write-Host "  minikube service todo-frontend" -ForegroundColor White
Write-Host ""
Write-Host "View dashboard:" -ForegroundColor Yellow
Write-Host "  minikube dashboard" -ForegroundColor White
Write-Host ""
