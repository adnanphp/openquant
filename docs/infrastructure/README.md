# Infrastructure (Phase 12)

## Docker
- `docker/api/Dockerfile` — multi-stage, non-root `appuser`, HEALTHCHECK `/health`
- `docker/frontend/Dockerfile` — Next.js standalone, non-root `nextjs`, HOSTNAME=0.0.0.0

## Traefik
- `traefik/traefik.yml` — entrypoints, Docker provider
- `traefik/dynamic.yml` — security-headers + rate-limit middlewares
- `docker-compose.prod.yml` — Traefik labels route `/api` → API, `/` → frontend

## Kubernetes (Kind)
- `k8s/` — Deployments, Services, Ingress, HPA, Postgres/Redis StatefulSets
- `kind load docker-image` to load local images
- NGINX Ingress Controller

## Terraform
- `terraform/main.tf` — Kind cluster + Kubernetes namespace + secret

## Run
- `make compose-prod-up` — Compose overlay
- `make tf-apply` → `make k8s-load-images` → `make k8s-apply`
