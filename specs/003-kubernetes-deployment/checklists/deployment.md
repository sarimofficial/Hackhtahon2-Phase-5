# Phase IV Deployment Validation Checklist

**Purpose**: Verify Phase IV deployment meets all success criteria
**Date**: 2026-01-30
**Feature**: Phase IV - Local Kubernetes Deployment

## Prerequisites

- [ ] Docker Desktop installed and running
- [ ] Minikube installed (v1.32+)
- [ ] kubectl installed (v1.28+)
- [ ] Helm installed (v3.13+)
- [ ] Phase III application source code available

## Infrastructure Setup

- [ ] Minikube cluster started with 4 CPUs, 8GB RAM
- [ ] Ingress addon enabled
- [ ] Dashboard addon enabled
- [ ] Metrics-server addon enabled
- [ ] Cluster health verified (`kubectl cluster-info`)

## Docker Images

- [ ] Frontend Dockerfile created (multi-stage, node:20-alpine)
- [ ] Backend Dockerfile created (multi-stage, python:3.13-slim)
- [ ] Frontend image built successfully
- [ ] Backend image built successfully
- [ ] Frontend image size < 200MB
- [ ] Backend image size < 150MB
- [ ] No secrets embedded in images (verified with `docker history`)
- [ ] Images use non-root users
- [ ] Images loaded into Minikube

## Health Check Endpoints

- [ ] Frontend `/api/health` endpoint implemented
- [ ] Frontend `/api/ready` endpoint implemented
- [ ] Backend `/health` endpoint implemented
- [ ] Backend `/ready` endpoint implemented
- [ ] Health endpoints return 200 OK

## Helm Charts

- [ ] Frontend Helm chart created (Chart.yaml, values.yaml, templates)
- [ ] Backend Helm chart created (Chart.yaml, values.yaml, templates)
- [ ] Frontend chart passes `helm lint`
- [ ] Backend chart passes `helm lint`
- [ ] Frontend chart renders correctly (`helm template`)
- [ ] Backend chart renders correctly (`helm template`)

## Kubernetes Secrets

- [ ] Secrets creation script created (`k8s/secrets/create-secrets.sh`)
- [ ] Kubernetes secret `todo-backend-secrets` created
- [ ] Secret contains COHERE_API_KEY
- [ ] Secret contains BETTER_AUTH_SECRET
- [ ] Secret contains DATABASE_URL
- [ ] No secrets committed to version control

## Deployment

- [ ] Backend Helm chart installed (`helm install todo-backend`)
- [ ] Frontend Helm chart installed (`helm install todo-frontend`)
- [ ] All backend pods reach Running state within 60 seconds
- [ ] All frontend pods reach Running state within 60 seconds
- [ ] Backend service created and accessible
- [ ] Frontend service created and accessible
- [ ] Pod restart count = 0 (stable deployment)

## Health & Observability

- [ ] Liveness probes configured for frontend
- [ ] Liveness probes configured for backend
- [ ] Readiness probes configured for frontend
- [ ] Readiness probes configured for backend
- [ ] All health checks passing
- [ ] Resource limits defined (CPU, memory)
- [ ] Resource requests defined (CPU, memory)
- [ ] Resource usage within limits (`kubectl top pods`)

## Functionality Testing

- [ ] Frontend accessible via port-forward or Ingress
- [ ] Backend accessible via port-forward or Ingress
- [ ] Frontend-backend communication working (service discovery)
- [ ] User authentication works
- [ ] Add task via natural language works
- [ ] List tasks works
- [ ] Complete task works
- [ ] Update task works
- [ ] Delete task works
- [ ] "Who am I?" query works
- [ ] Conversation history persists
- [ ] All Phase III features functional (100% parity)

## Resilience Testing

- [ ] Delete a frontend pod - verify automatic restart
- [ ] Delete a backend pod - verify automatic restart
- [ ] New pods start within 60 seconds
- [ ] Service availability maintained during pod restart
- [ ] No data loss during pod restart

## Documentation

- [ ] Minikube setup guide created (`specs/deployment/minikube.md`)
- [ ] Docker strategy documented (`specs/deployment/docker.md`)
- [ ] Quickstart guide created (`specs/003-kubernetes-deployment/quickstart.md`)
- [ ] Helm chart documentation complete
- [ ] Secrets management documented
- [ ] Troubleshooting guides included
- [ ] README updated with Phase IV deployment

## Security

- [ ] No secrets in version control (verified with `git status`)
- [ ] All containers run as non-root users
- [ ] Secrets properly isolated in Kubernetes Secrets
- [ ] Security contexts enforced in deployments
- [ ] .gitignore configured for k8s/secrets/

## Demo & Validation

- [ ] Screenshots captured (Docker build, dashboard, pods, chatbot)
- [ ] Deployment logs saved
- [ ] Demo script created (deploy-break-heal)
- [ ] AI DevOps operations documented (3+ operations)
- [ ] Deployment completes in < 15 minutes
- [ ] Judge validation guide created

## Success Criteria (from spec.md)

- [ ] SC-001: Docker images < 200MB (frontend), < 150MB (backend)
- [ ] SC-002: Deployment completes in < 15 minutes
- [ ] SC-003: All pods Running within 60 seconds
- [ ] SC-004: 100% Phase III functional parity
- [ ] SC-005: Automatic recovery < 30 seconds
- [ ] SC-006: Zero secrets in version control
- [ ] SC-007: Resource utilization within limits
- [ ] SC-008: 3+ AI DevOps operations documented
- [ ] SC-009: Judge validation < 10 minutes
- [ ] SC-010: Documentation enables replication

## Final Validation

- [ ] All 22 success criteria above are met
- [ ] Deployment is demo-ready for hackathon judges
- [ ] No errors or warnings in Minikube dashboard
- [ ] All documentation is accurate and complete

---

**Validation Status**: ⏳ PENDING

**Completed Items**: 0 / 90

**Next Action**: Execute deployment following `quickstart.md` guide

**Notes**: This checklist should be completed after deployment execution to verify Phase IV meets all requirements.
