#!/bin/bash
set -e

echo "🚀 Setting up Minikube for Todo application..."

# Check prerequisites
echo "📋 Checking prerequisites..."
command -v docker >/dev/null 2>&1 || { echo "❌ Docker not found. Please install Docker first."; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "❌ kubectl not found. Please install kubectl first."; exit 1; }
command -v helm >/dev/null 2>&1 || { echo "❌ Helm not found. Please install Helm first."; exit 1; }
command -v dapr >/dev/null 2>&1 || { echo "❌ Dapr CLI not found. Please install Dapr CLI first."; exit 1; }
command -v minikube >/dev/null 2>&1 || { echo "❌ Minikube not found. Please install Minikube first."; exit 1; }

echo "✅ All prerequisites found"

# Start Minikube
echo ""
echo "📦 Starting Minikube cluster (4 CPUs, 8GB RAM)..."
minikube start --cpus=4 --memory=8192 --driver=docker

# Verify cluster
echo ""
echo "✅ Verifying cluster..."
kubectl get nodes

# Enable ingress addon
echo ""
echo "🌐 Enabling ingress addon..."
minikube addons enable ingress

# Wait for ingress controller
echo ""
echo "⏳ Waiting for ingress controller to be ready..."
kubectl wait --namespace ingress-nginx \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/component=controller \
  --timeout=120s || echo "⚠️  Ingress controller not ready yet (continuing anyway)"

# Install Dapr
echo ""
echo "🎯 Installing Dapr control plane..."
dapr init -k

# Wait for Dapr
echo ""
echo "⏳ Waiting for Dapr control plane to be ready..."
kubectl wait --namespace dapr-system \
  --for=condition=ready pod \
  --selector=app=dapr-operator \
  --timeout=180s || echo "⚠️  Dapr not ready yet (continuing anyway)"

# Create namespace
echo ""
echo "📁 Creating todo namespace..."
kubectl create namespace todo 2>/dev/null || echo "ℹ️  Namespace 'todo' already exists"

# Verify setup
echo ""
echo "✅ Verifying setup..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Minikube Status:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
minikube status
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Dapr Control Plane:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get pods -n dapr-system
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Setup complete! Ready to deploy services."
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Next steps:"
echo "  1. Deploy services: ./deploy-all.sh"
echo "  2. Access services: ./port-forward.sh"
echo ""
