# 🚀 Deployments — CI/CD Pipeline

## Purpose

The **CI/CD Pipeline** automates building, testing, and deploying code changes — managing build artifacts, test execution, deployment orchestration, and quality verification.

---

## Pipeline Architecture

```
                    ┌─────────────────────────────────────┐
│           CI/CD PIPELINE               │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Source Stage              │   │
│  │  (lint, build, version)     │   │
│  └──────────┬───────────────────┘   │
│             │                       │
│  ┌──────────▼───────────────────┐   │
│  │    Test Stage                │   │
│  │  (unit, integration, e2e)   │   │
│  └──────────┬───────────────────┘   │
│             │                       │
│  ┌──────────▼───────────────────┐   │
│  │    Quality Stage             │   │
│  │  (security scan, coverage)   │   │
│  └──────────┬───────────────────┘   │
│             │                       │
│  ┌──────────▼───────────────────┐   │
│  │    Deploy Stage              │   │
│  │  (artifact → environment)    │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────┘
```

---

## Pipeline Stages

| Stage | Steps | Timeout | Failure Action |
|---|---|---|---|
| **Source** | Checkout, Dependency install, Lint, Version bump, Build | 10 min | Fail pipeline |
| **Test** | Unit tests, Integration tests, Test report | 20 min | Fail pipeline |
| **Quality** | Security scan, Coverage check, SonarQube, License check | 15 min | Fail pipeline |
| **Deploy (Staging)** | Artifact push, Config injection, Staging deploy, Smoke test | 10 min | Alert team |
| **Deploy (Prod)** | Approval gate, Canary deploy, Health check, Full roll-out | 30 min | Auto-rollback |

---

## Pipeline Triggers

| Trigger | Branch | Action | Deploy Target |
|---|---|---|---|
| **Push** | feat/*, fix/*, chore/* | Build + Test + Quality | Staging (auto) |
| **Pull Request** | Any → main | Build + Test + Quality | — |
| **Merge to Main** | main | Full pipeline | Staging → Prod (with approval) |
| **Tag** | v*.*.* | Full pipeline | Prod |
| **Manual** | Any | Full pipeline | Per request |
| **Scheduled** | main | Deploy latest | Staging (daily) |

---

## Build Artifacts

| Artifact | Format | Retention | Location |
|---|---|---|---|
| **Docker Image** | OCI | 30 days | Registry |
| **Source Bundle** | ZIP | 90 days | Object store |
| **Config Package** | JSON/YAML | 30 days | Config store |
| **Test Reports** | JUnit XML | 90 days | CI storage |
| **Security Reports** | SARIF | 365 days | Security storage |

---

## Pipeline SOP

```
1. Source Stage:
   ├─ git checkout
   ├─ npm install / pip install
   ├─ lint check
   ├─ version bump (semver)
   └─ build artifacts

2. Test Stage:
   ├─ unit tests (coverage threshold: 80%)
   ├─ integration tests (all pass)
   └─ e2e tests (all pass)

3. Quality Stage:
   ├─ SAST security scan (critical=0, high=0)
   ├─ dependency vulnerability scan
   ├─ code quality gate (duplication < 5%)
   └─ license compliance check

4. Deploy to Staging:
   ├─ push artifact to registry
   ├─ inject staging configuration
   ├─ deploy to staging environment
   ├─ smoke test (5 health checks)
   └─ tag deployment in artifact store

5. Deploy to Production:
   ├─ approval from Operations
   ├─ canary deploy (10% traffic, 5 min)
   ├─ health check verification
   ├─ progress to 50% (5 min)
   ├─ health check verification
   └─ full rollout (100%, 5 min monitoring)
```

---

## Governance

1. **Pipeline as Code** — Pipeline definitions are version-controlled alongside code. No manual pipelines.
2. **All Stages Required** — All stages must complete successfully for production deployment. No skipping.
3. **Failed Stage Stops Pipeline** — A failed stage stops all subsequent stages. No partial deployment.
4. **Immutable Builds** — Build once, deploy many. Artifacts are not rebuilt for different environments.
5. **Pipeline Audit** — Every pipeline execution is logged: commit, stages, results, duration, artifacts.
6. **Deployment Window** — Production deployments only during business hours (Mon-Thu, 9am-4pm ET).
7. **Canary Requirement** — Every production deployment passes through canary. No direct production deploys.
8. **Rollback Preparedness** — Every deployment has a rollback plan. Rollback plan verified before deploy.
