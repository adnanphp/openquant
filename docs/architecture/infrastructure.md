# OpenQuant — Infrastructure

## 1. Target topology

```mermaid
flowchart TB
    subgraph host[Host / Nutanix or laptop]
        subgraph proxy[Traefik]
            TLS[TLS termination]
            RT[Routing + rate limit]
        end
        subgraph app[App namespace]
            API[FastAPI x N]
            WEB[Next.js x N]
            ASSIST[Assistant service]
        end
        subgraph data[Data namespace]
            PG[(PostgreSQL/Timescale)]
            RD[(Redis)]
            MN[(MinIO)]
            OS[(OpenSearch)]
            KFK[(Kafka)]
        end
        subgraph pipelines[Pipeline namespace]
            AF[Airflow]
            SPK[Spark]
            MLF[MLflow]
        end
        subgraph obs[Observability namespace]
            PR[Prometheus]
            GR[Grafana]
            LK[Loki]
            PT[Promtail]
        end
    end
    TLS --> RT --> API & WEB
    API --> PG & RD & OS
    API --> MLF
    WEB --> API
    ASSIST --> API
    AF --> pipelines
    PR --> GR
    LK --> GR
2. Local development (Phase 0 → Phase 12)
Phase 0 uses nothing but Python + git. Docker Compose is introduced in
Phase 12 (infrastructure), when there is a real stack to containerize.

Phase	Local runtime
0	Python venv + git
1–2	Python + local Postgres (or Docker one-liner)
3	Docker Compose: Postgres, MinIO, Kafka, Airflow, Spark
4–8	Same Compose stack + dbt + MLflow + Feast
9–11	+ API, frontend, OpenSearch, pgvector, Ollama
12	Full Compose + Traefik + Kind (K8s) + Terraform
13	+ Prometheus, Grafana, Loki, Promtail, OpenTelemetry
14	+ CI/CD GitHub Actions
3. Kubernetes (Phase 12, Kind for local)
Namespaces:

openquant-app — API, frontend, assistant

openquant-data — Postgres, Redis, MinIO, OpenSearch, Kafka (StatefulSets)

openquant-pipelines — Airflow, Spark, MLflow

openquant-obs — Prometheus, Grafana, Loki

Resources per namespace: Deployments, Services, ConfigMaps, Secrets,
PersistentVolumeClaims, Ingress, NetworkPolicies, HPA on API/frontend.

4. Infrastructure as Code (Terraform, Phase 12)
Terraform manages:

Kind cluster provisioning (or existing cluster)

Kubernetes namespaces and Helm releases

MinIO buckets (bronze, silver, gold)

Monitoring stack resources

State backend: MinIO S3-compatible bucket.

5. Serverless (optional, Phase 12)
OpenFaaS deploys predict-fn (model inference) to demonstrate serverless
deployment. Justified in ADR because inference traffic is bursty and
independent of the main API.

6. Configuration and secrets
.env for local; never committed (.gitignore)

.env.example committed with all keys listed, values empty

Docker secrets / Kubernetes Secrets for deployed environments

Secret scanning in CI (gitleaks / trivy)

7. Environments
Env	Purpose	Runtime
dev	Local developer	venv / Compose
test	CI	Compose + ephemeral DB
local-k8s	Portfolio demo	Kind + Helm
prod	Not targeted in v1	—
8. Reliability targets (Phase 13)
API p95 latency < 300 ms (cached: < 50 ms)

Ingestion success rate > 99% per daily run

Pipeline SLA: Gold tables fresh by 07:00 local

Model inference p95 < 150 ms

Backup: Postgres daily dump to MinIO; restore runbook in
docs/runbooks/restore.md
