# Todo App - User Guide

## 🌐 Access the Application

**Frontend**: http://localhost:3000
**Backend API**: http://localhost:8000
**API Documentation**: http://localhost:8000/docs

---

## 📱 Using the Frontend

### 1. Open the Application
Open your browser and go to: http://localhost:3000

### 2. Create an Account
- Click "Sign Up" or "Register"
- Enter your email and password
- Submit the form

### 3. Log In
- Enter your credentials
- Click "Log In"

### 4. Manage Tasks
- **Create Task**: Click "Add Task" or "New Task"
- **View Tasks**: See all your tasks in the list
- **Update Task**: Click on a task to edit it
- **Delete Task**: Click the delete button on a task
- **Mark Complete**: Check the checkbox to mark as done

### 5. Use the AI Chatbot
- Look for the chat icon or "Chat" button
- Type your message
- The AI will respond using Cohere API
- Ask questions about your tasks or get help

---

## 🔧 API Usage

### Health Check
```bash
curl http://localhost:8000/health
```

### List All Tasks
```bash
curl http://localhost:8000/api/tasks \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Create a Task
```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "My New Task",
    "description": "Task description",
    "completed": false
  }'
```

### Update a Task
```bash
curl -X PUT http://localhost:8000/api/tasks/{task_id} \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Updated Task",
    "completed": true
  }'
```

### Delete a Task
```bash
curl -X DELETE http://localhost:8000/api/tasks/{task_id} \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Chat with AI
```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "Hello, can you help me organize my tasks?"
  }'
```

---

## 🔍 Monitoring

### View Logs
```bash
# Backend logs
kubectl logs -f -l app=todo-backend

# Frontend logs
kubectl logs -f -l app=todo-frontend

# Specific pod logs
kubectl logs -f <pod-name>
```

### Check Pod Status
```bash
kubectl get pods
```

### Check Services
```bash
kubectl get svc
```

### Access Kubernetes Dashboard
```bash
minikube dashboard
```

---

## 🛠️ Troubleshooting

### Frontend Not Loading
1. Check if port-forward is running
2. Verify pods are running: `kubectl get pods`
3. Check frontend logs: `kubectl logs -l app=todo-frontend`

### Backend API Not Responding
1. Check backend health: `curl http://localhost:8000/health`
2. Verify pods are ready: `kubectl get pods`
3. Check backend logs: `kubectl logs -l app=todo-backend`

### Database Connection Issues
1. Verify DATABASE_URL secret is correct
2. Check backend logs for connection errors
3. Ensure Neon database is accessible

### Authentication Issues
1. Clear browser cookies and cache
2. Check BETTER_AUTH_SECRET is set correctly
3. Try creating a new account

---

## 📊 Current Deployment

```
Pods:
  - todo-backend: 2/2 running
  - todo-frontend: 2/2 running

Services:
  - todo-backend: ClusterIP (8000)
  - todo-frontend: ClusterIP (3000)

Database:
  - Neon PostgreSQL (connected)

Secrets:
  - COHERE_API_KEY: ✅ Set
  - BETTER_AUTH_SECRET: ✅ Set
  - DATABASE_URL: ✅ Set
```

---

## 🔄 Restart Services

### Restart Backend
```bash
kubectl rollout restart deployment todo-backend
```

### Restart Frontend
```bash
kubectl rollout restart deployment todo-frontend
```

### Restart Both
```bash
kubectl rollout restart deployment todo-backend todo-frontend
```

---

## 🛑 Stop the Application

### Stop Port Forwards
Press `Ctrl+C` in the terminals running port-forward

### Delete Deployments
```bash
helm uninstall todo-backend
helm uninstall todo-frontend
```

### Stop Minikube
```bash
minikube stop
```

### Delete Everything
```bash
minikube delete
```

---

## 📞 Support

### Documentation
- `DEPLOYMENT_SUCCESS.md` - Complete deployment report
- `DEPLOYMENT_STATUS.md` - Detailed status
- `QUICKSTART.md` - Quick start guide

### Useful Commands
```bash
# Get all resources
kubectl get all

# Describe a pod
kubectl describe pod <pod-name>

# Execute command in pod
kubectl exec -it <pod-name> -- /bin/bash

# View Helm releases
helm list

# Upgrade Helm release
helm upgrade todo-backend ./charts/backend
```

---

**Status**: ✅ All Systems Operational
**Ready for**: Production Use
