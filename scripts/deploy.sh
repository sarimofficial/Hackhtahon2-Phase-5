#!/bin/bash

# Phase IV Deployment Script - Simplified Version
# Execute this in PowerShell or CMD where tools are installed

set -e

echo "========================================="
echo "Phase IV - Todo Chatbot Deployment"
echo "========================================="
echo ""

# Step 1: Start Minikube
echo "Step 1: Starting Minikube..."
minikube start --driver=docker --cpus=4 --memory=8192
minikube addons enable ingress dashboard metrics-server
echo "✓ Minikube ready"
echo ""

# Step 2: Build images
echo "Step 2: Building Docker images..."
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend
echo "✓ Images built"
echo ""

# Step 3: Load images
echo "Step 3: Loading images into Minikube..."
minikube image load todo-frontend:latest
minikube image load todo-backend:latest
echo "✓ Images loaded"
echo ""

# Step 4: Create secrets
echo "Step 4: Creating secrets..."
echo "Enter COHERE_API_KEY:"
read -s COHERE_API_KEY
echo "Enter BETTER_AUTH_SECRET:"
read -s BETTER_AUTH_SECRET
echo "Enter DATABASE_URL:"
read -s DATABASE_URL

kubectl create secret generic todo-backend-secrets \
    --from-literal=COHERE_API_KEY="$COHERE_API_KEY" \
    --from-literal=BETTER_AUTH_SECRET="$BETTER_AUTH_SECRET" \
    --from-literal=DATABASE_URL="$DATABASE_URL"
echo "✓ Secrets created"
echo ""

# Step 5: Deploy backend
echo "Step 5: Deploying backend..."
helm install todo-backend ./charts/backend
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-backend --timeout=120s
echo "✓ Backend deployed"
echo ""

# Step 6: Deploy frontend
echo "Step 6: Deploying frontend..."
helm install todo-frontend ./charts/frontend
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=todo-frontend --timeout=120s
echo "✓ Frontend deployed"
echo ""

# Step 7: Verify
echo "========================================="
echo "Deployment Complete!"
echo "========================================="
echo ""
kubectl get pods
echo ""
kubectl get svc
echo ""
echo "Access application:"
echo "  kubectl port-forward svc/todo-frontend 3000:3000"
echo "  Open: http://localhost:3000"
