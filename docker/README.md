# Docker Build Instructions

This directory contains Dockerfiles for containerizing the Phase III AI Todo Chatbot application.

## Structure

- `frontend.Dockerfile` - Multi-stage Dockerfile for Next.js frontend
- `backend.Dockerfile` - Multi-stage Dockerfile for FastAPI backend
- `.dockerignore.frontend` - Build exclusions for frontend
- `.dockerignore.backend` - Build exclusions for backend

## Build Commands

### Frontend

```bash
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend
```

**Target Size**: < 200MB

### Backend

```bash
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend
```

**Target Size**: < 150MB

## Image Optimization

Both Dockerfiles use multi-stage builds to minimize final image size:

1. **Dependencies Stage**: Install all build dependencies
2. **Build Stage**: Compile/build the application
3. **Production Stage**: Copy only runtime artifacts, use minimal base image

### Frontend Optimization
- Base image: `node:20-alpine`
- Production dependencies only
- Optimized Next.js build
- Non-root user for security

### Backend Optimization
- Base image: `python:3.13-slim`
- UV for fast dependency management
- Minimal system packages
- Non-root user for security

## Testing Locally

### Frontend
```bash
docker run -p 3000:3000 -e NEXT_PUBLIC_API_URL=http://localhost:8000 todo-frontend:latest
```

### Backend
```bash
docker run -p 8000:8000 \
  -e COHERE_API_KEY=your_key \
  -e BETTER_AUTH_SECRET=your_secret \
  -e DATABASE_URL=your_db_url \
  todo-backend:latest
```

## Loading into Minikube

```bash
minikube image load todo-frontend:latest
minikube image load todo-backend:latest
```

## Verification

Check image sizes:
```bash
docker images | grep todo-
```

Inspect image layers:
```bash
docker history todo-frontend:latest
docker history todo-backend:latest
```

Verify no secrets embedded:
```bash
docker history todo-frontend:latest --no-trunc | grep -i "secret\|key\|password"
docker history todo-backend:latest --no-trunc | grep -i "secret\|key\|password"
```
