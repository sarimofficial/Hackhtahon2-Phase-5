#!/bin/bash

echo "🌐 Setting up port forwarding to Minikube services..."

# Kill existing port forwards
echo "🛑 Stopping any existing port forwards..."
pkill -f "kubectl port-forward" 2>/dev/null || true
sleep 2

# Check if services exist
kubectl get svc backend -n todo >/dev/null 2>&1 || {
    echo "❌ Backend service not found. Deploy services first with ./deploy-all.sh"
    exit 1
}

# Forward backend
echo ""
echo "📡 Forwarding backend (localhost:8000)..."
kubectl port-forward svc/backend 8000:8000 -n todo > /dev/null 2>&1 &
BACKEND_PID=$!

# Forward frontend
echo "📡 Forwarding frontend (localhost:3000)..."
kubectl port-forward svc/frontend 3000:3000 -n todo > /dev/null 2>&1 &
FRONTEND_PID=$!

# Wait for port forwards to establish
echo ""
echo "⏳ Waiting for connections to establish..."
sleep 3

# Test backend connection
echo ""
echo "🔍 Testing backend connection..."
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is accessible at http://localhost:8000"
else
    echo "⚠️  Backend health check failed (service may still be starting)"
fi

# Display access information
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Port forwarding active!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Access services at:"
echo "  Backend:  http://localhost:8000"
echo "  Frontend: http://localhost:3000"
echo ""
echo "Test backend health:"
echo "  curl http://localhost:8000/health"
echo ""
echo "View backend API docs:"
echo "  curl http://localhost:8000/docs"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "Port forwarding is running in the background."
echo "To stop port forwarding, run:"
echo "  pkill -f 'kubectl port-forward'"
echo ""
echo "Or press Ctrl+C to stop this script (port forwards will continue)"
echo ""

# Keep script running
echo "Press Ctrl+C to exit (port forwards will continue in background)..."
wait
