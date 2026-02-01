# Phase IV - Quick Start Guide

## 🎉 Deployment Complete!

Your Todo application is now running on Kubernetes!

---

## 🌐 Access Your Application

### Frontend (Web UI)
**URL**: http://localhost:3001

Open this in your browser to:
- Create an account
- Manage your tasks
- Use the AI chatbot

### Backend (API)
**URL**: http://localhost:8000

**Health Check**:
```bash
curl http://localhost:8000/health
```

---

## 📊 Current Status

```
✅ Frontend:  2/2 pods running
✅ Backend:   2/2 pods running
✅ Database:  Connected to Neon PostgreSQL
✅ Services:  Both accessible
```

---

## 🧪 Test the Application

### 1. Open the Frontend
```bash
# Open in your browser
http://localhost:3001
```

### 2. Test the Backend API
```bash
# Health check
curl http://localhost:8000/health

# List tasks (requires authentication)
curl http://localhost:8000/api/tasks

# API documentation
curl http://localhost:8000/docs
```

### 3. View Logs
```bash
# Backend logs
kubectl logs -f -l app=todo-backend

# Frontend logs
kubectl logs -f -l app=todo-frontend
```

---

## 🔧 Useful Commands

### Check Status
```bash
# All resources
kubectl get all

# Just pods
kubectl get pods

# Services
kubectl get svc
```

### Restart Deployments
```bash
# Restart backend
kubectl rollout restart deployment todo-backend

# Restart frontend
kubectl rollout restart deployment todo-frontend
```

### Update Secrets
```bash
# Delete existing secret
kubectl delete secret todo-backend-secrets

# Create new secret
kubectl create secret generic todo-backend-secrets \
  --from-literal=COHERE_API_KEY="your_key" \
  --from-literal=BETTER_AUTH_SECRET="your_secret" \
  --from-literal=DATABASE_URL="postgresql+asyncpg://user:pass@host/db"

# Restart backend to apply
kubectl rollout restart deployment todo-backend
```

### Access Kubernetes Dashboard
```bash
minikube dashboard
```

---

## 📁 Documentation

- `DEPLOYMENT_SUCCESS.md` - Complete deployment report
- `DEPLOYMENT_STATUS.md` - Detailed status and troubleshooting
- `DEPLOYMENT_COMPLETE.md` - Initial deployment guide

---

## 🚀 Next Steps

1. **Test the application** - Create tasks, test chatbot
2. **Verify persistence** - Restart pods and check data persists
3. **Monitor logs** - Watch for any errors
4. **Scale if needed** - Increase replicas for load testing

---

## 🛑 Stop the Application

```bash
# Stop port-forwards (Ctrl+C in terminals)

# Delete deployments
helm uninstall todo-backend
helm uninstall todo-frontend

# Stop Minikube
minikube stop
```

---

**Status**: ✅ All Systems Operational
**Ready for**: Production Testing
