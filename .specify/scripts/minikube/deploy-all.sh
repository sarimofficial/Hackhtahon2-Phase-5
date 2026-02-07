#!/bin/bash
set -e

echo "🚀 Deploying all services to Minikube..."

# Check if namespace exists
kubectl get namespace todo >/dev/null 2>&1 || {
    echo "❌ Namespace 'todo' not found. Run setup-minikube.sh first."
    exit 1
}

# Check if Dapr components directory exists
if [ ! -d "k8s/dapr-components" ]; then
    echo "⚠️  Warning: k8s/dapr-components directory not found. Skipping Dapr components deployment."
else
    # Deploy Dapr components
    echo ""
    echo "📦 Deploying Dapr components..."
    kubectl apply -f k8s/dapr-components/ -n todo || echo "⚠️  Some Dapr components may have failed to deploy"
fi

# Deploy backend
echo ""
echo "📦 Deploying backend..."
helm install backend ./k8s/charts/backend -n todo \
  --set image.pullPolicy=Never \
  --set image.tag=latest

# Deploy frontend
echo ""
echo "📦 Deploying frontend..."
helm install frontend ./k8s/charts/frontend -n todo \
  --set image.pullPolicy=Never \
  --set image.tag=latest

# Deploy notification-service
echo ""
echo "📦 Deploying notification-service..."
helm install notification-service ./k8s/charts/notification-service -n todo \
  --set image.pullPolicy=Never \
  --set image.tag=latest

# Deploy recurring-service
echo ""
echo "📦 Deploying recurring-service..."
helm install recurring-service ./k8s/charts/recurring-service -n todo \
  --set image.pullPolicy=Never \
  --set image.tag=latest

# Wait for pods to be ready
echo ""
echo "⏳ Waiting for pods to be ready (this may take a few minutes)..."
echo ""

# Wait for backend
echo "Waiting for backend..."
kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/name=backend \
  --timeout=180s || echo "⚠️  Backend pods not ready yet"

# Wait for frontend
echo "Waiting for frontend..."
kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/name=frontend \
  --timeout=180s || echo "⚠️  Frontend pods not ready yet"

# Wait for notification-service
echo "Waiting for notification-service..."
kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/name=notification-service \
  --timeout=180s || echo "⚠️  Notification service pods not ready yet"

# Wait for recurring-service
echo "Waiting for recurring-service..."
kubectl wait --namespace todo \
  --for=condition=ready pod \
  --selector=app.kubernetes.io/name=recurring-service \
  --timeout=180s || echo "⚠️  Recurring service pods not ready yet"

# Verify deployment
echo ""
echo "✅ Verifying deployment..."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Helm Releases:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
helm list -n todo
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Pods:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get pods -n todo
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Services:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
kubectl get svc -n todo
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Deployment complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "To access services locally, run:"
echo "  ./port-forward.sh"
echo ""
echo "Or manually:"
echo "  kubectl port-forward svc/backend 8000:8000 -n todo &"
echo "  kubectl port-forward svc/frontend 3000:3000 -n todo &"
echo ""
