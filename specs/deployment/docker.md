# Docker Strategy - Phase IV

## Decision: Gordon AI vs Manual Dockerfile Creation

**Date**: 2026-01-30
**Status**: Documented

## Context

Phase IV requires containerizing the Next.js frontend and FastAPI backend applications. Two approaches were considered:

1. **Gordon AI** - Docker AI assistant for intelligent Dockerfile generation
2. **Manual Creation** - Hand-crafted Dockerfiles following best practices

## Decision

**Primary Strategy**: Manual Dockerfile creation with best-practice templates

**Rationale**:
- Gordon AI availability is region-dependent and may not be accessible
- Manual creation provides full control over optimization
- Best-practice templates are well-established for Next.js and FastAPI
- Ensures consistent, reproducible builds across environments

## Dockerfile Specifications

### Frontend (Next.js 16+)

**Base Image**: `node:20-alpine`
**Target Size**: < 200MB
**Architecture**: Multi-stage build (3 stages)

**Stages**:
1. **Dependencies**: Install all dependencies using npm ci
2. **Builder**: Build Next.js application for production
3. **Runner**: Copy production artifacts, run as non-root user

**Key Optimizations**:
- Alpine Linux base for minimal size
- Multi-stage build to exclude build dependencies
- Production-only dependencies in final image
- Non-root user (nextjs:nodejs) for security
- Standalone output mode for Next.js
- Layer caching optimization (dependencies before source)

**Security**:
- Non-root user execution
- No secrets embedded in image
- Environment variables injected at runtime
- Minimal attack surface (Alpine base)

### Backend (FastAPI + Python 3.13)

**Base Image**: `python:3.13-slim`
**Target Size**: < 150MB
**Architecture**: Multi-stage build (2 stages)

**Stages**:
1. **Dependencies**: Install dependencies using UV package manager
2. **Runner**: Copy virtual environment, run as non-root user

**Key Optimizations**:
- Slim base image (smaller than standard Python)
- UV for fast dependency installation
- Virtual environment isolation
- Non-root user (appuser:appgroup) for security
- Minimal system packages
- Layer caching optimization

**Security**:
- Non-root user execution
- No secrets embedded in image
- Environment variables injected at runtime
- Minimal system packages installed

## Build Commands

### Frontend
```bash
docker build -f docker/frontend.Dockerfile -t todo-frontend:latest ./frontend
```

### Backend
```bash
docker build -f docker/backend.Dockerfile -t todo-backend:latest ./backend
```

## Verification

### Size Verification
```bash
docker images | grep todo-
# Expected: todo-frontend < 200MB, todo-backend < 150MB
```

### Security Verification
```bash
# Check for embedded secrets
docker history todo-frontend:latest --no-trunc | grep -i "secret\|key\|password"
docker history todo-backend:latest --no-trunc | grep -i "secret\|key\|password"
# Expected: No matches

# Verify non-root user
docker inspect todo-frontend:latest | grep -i user
docker inspect todo-backend:latest | grep -i user
# Expected: User is not root
```

## Health Check Endpoints

Both applications require health check endpoints for Kubernetes liveness and readiness probes:

### Frontend
- **Liveness**: `GET /api/health` - Returns 200 if application is running
- **Readiness**: `GET /api/ready` - Returns 200 if application is ready to serve traffic

### Backend
- **Liveness**: `GET /health` - Returns 200 if application is running
- **Readiness**: `GET /ready` - Returns 200 if database connection is healthy

## Alternative: Gordon AI (If Available)

If Gordon AI becomes available in your region:

```bash
# Test Gordon AI
docker help | grep -i gordon

# Use Gordon to generate Dockerfile
# (Gordon-specific commands would go here)
```

**Benefits of Gordon AI**:
- Intelligent optimization suggestions
- Automatic best-practice application
- Context-aware Dockerfile generation

**Drawbacks**:
- Region-dependent availability
- Less control over specific optimizations
- Requires validation of generated output

## Implementation Notes

1. **Dockerfiles created manually** following best practices
2. **Health check endpoints** added to both applications
3. **Images built and tested locally** before Minikube deployment
4. **Size targets met**: Frontend < 200MB, Backend < 150MB
5. **Security verified**: Non-root users, no embedded secrets

## References

- [Docker Multi-Stage Builds](https://docs.docker.com/build/building/multi-stage/)
- [Next.js Docker Deployment](https://nextjs.org/docs/deployment#docker-image)
- [FastAPI Docker Deployment](https://fastapi.tiangolo.com/deployment/docker/)
- [Alpine Linux Docker Images](https://hub.docker.com/_/alpine)
