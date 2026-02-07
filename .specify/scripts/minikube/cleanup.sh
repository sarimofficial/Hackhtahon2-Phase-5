#!/bin/bash

echo "🧹 Cleaning up Minikube deployment..."
echo ""

# Ask for confirmation
read -p "This will delete all services and the todo namespace. Continue? (y/N) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

# Stop port forwards
echo ""
echo "🛑 Stopping port forwards..."
pkill -f "kubectl port-forward" 2>/dev/null || echo "No port forwards running"

# Delete Helm releases
echo ""
echo "🗑️  Deleting Helm releases..."
helm uninstall backend -n todo 2>/dev/null || echo "Backend release not found"
helm uninstall frontend -n todo 2>/dev/null || echo "Frontend release not found"
helm uninstall notification-service -n todo 2>/dev/null || echo "Notification service release not found"
helm uninstall recurring-service -n todo 2>/dev/null || echo "Recurring service release not found"

# Wait for resources to be deleted
echo ""
echo "⏳ Waiting for resources to be deleted..."
sleep 10

# Delete namespace
echo ""
echo "🗑️  Deleting namespace..."
kubectl delete namespace todo --timeout=60s 2>/dev/null || echo "Namespace already deleted"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Cleanup complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Minikube cluster is still running."
echo ""
echo "To stop Minikube:"
echo "  minikube stop"
echo ""
echo "To delete Minikube cluster completely:"
echo "  minikube delete"
echo ""
echo "To start fresh:"
echo "  ./setup-minikube.sh"
echo ""
