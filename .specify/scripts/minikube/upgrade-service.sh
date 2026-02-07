#!/bin/bash
set -e

SERVICE=$1
IMAGE_TAG=${2:-latest}

if [ -z "$SERVICE" ]; then
    echo "Usage: ./upgrade-service.sh <service-name> [image-tag]"
    echo ""
    echo "Examples:"
    echo "  ./upgrade-service.sh backend"
    echo "  ./upgrade-service.sh backend v1.2.3"
    echo "  ./upgrade-service.sh frontend latest"
    echo ""
    echo "Available services: backend, frontend, notification-service, recurring-service"
    exit 1
fi

echo "🔄 Upgrading $SERVICE to $IMAGE_TAG..."

# Check if service directory exists
if [ ! -d "./$SERVICE" ] && [ ! -d "./services/$SERVICE" ]; then
    echo "❌ Service directory not found: ./$SERVICE or ./services/$SERVICE"
    exit 1
fi

# Determine service directory
SERVICE_DIR="./$SERVICE"
if [ ! -d "$SERVICE_DIR" ]; then
    SERVICE_DIR="./services/$SERVICE"
fi

# Build Docker image
echo ""
echo "🏗️  Building Docker image..."
docker build -t $SERVICE:$IMAGE_TAG $SERVICE_DIR

# Load image to Minikube
echo ""
echo "📦 Loading image to Minikube..."
minikube image load $SERVICE:$IMAGE_TAG

# Upgrade Helm release
echo ""
echo "⬆️  Upgrading Helm release..."
helm upgrade $SERVICE ./k8s/charts/$SERVICE \
  --set image.tag=$IMAGE_TAG \
  --set image.pullPolicy=Never \
  -n todo

# Watch rollout
echo ""
echo "👀 Watching rollout status..."
kubectl rollout status deployment/$SERVICE -n todo --timeout=180s

# Verify pods
echo ""
echo "✅ Verifying new pods..."
kubectl get pods -n todo -l app.kubernetes.io/name=$SERVICE

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Upgrade complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "View Helm history:"
echo "  helm history $SERVICE -n todo"
echo ""
echo "Rollback if needed:"
echo "  helm rollback $SERVICE -n todo"
echo ""
