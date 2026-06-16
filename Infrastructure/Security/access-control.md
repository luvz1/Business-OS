# 🔒 Security — Access Control

## Purpose

**Access Control** manages authentication and authorization across all systems — enforcing role-based access control (RBAC), permission policies, session management, and access audit trails.

---

## Access Control Architecture

```
                    ┌─────────────────────────────────────┐
│           ACCESS CONTROL              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Identity Provider         │   │
│  │  (agents, systems, users)   │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Auth   │    │  Session   │     │
│  │  Engine │    │  Manager   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Policy Enforcement      │    │
│  │  (RBAC, ABAC, perms)      │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Role Definitions

| Role | Scope | Permissions | Assigned To |
|---|---|---|---|
| **Admin** | Global | Full system access | Platform, CTO |
| **Operations** | Global | Read + Execute on all systems | Operations-Agent |
| **Agent** | Assigned systems | Agent-specific tool execution | All agents |
| **Developer** | Dev/Staging | Read + Write on non-prod | Platform team |
| **Viewer** | Global | Read only | Dashboard, Analytics |
| **Auditor** | Global | Read + Audit log access | Compliance, Security |

---

## Permission Model

```
├─ Resources: system, tool, data, config, secret
├─ Actions: create, read, update, delete, execute
├─ Conditions: source_ip, time_range, environment
└─ Effect: Allow, Deny (deny takes precedence)

Example policies:
├─ Agent → Read tools from ToolRegistry, Execute assigned tools
├─ Operations → Read all systems, Execute runbooks, Update configs
├─ Security → Read audit logs, Manage secrets, Block access
└─ Viewer → Read dashboards, Read metrics, Read knowledge
```

---

## Authentication Methods

| Method | Strength | Use Case | Session Length |
|---|---|---|---|
| **API Key** | Medium | System-to-system | Per-request |
| **JWT Token** | High | Agent-to-system | 1 hour |
| **OAuth 2.0** | High | External API access | 1 hour + refresh |
| **mTLS** | Very High | Inter-service | Per-connection |
| **Session Cookie** | Medium | Dashboard access | 24 hours |

---

## Session Management

```
Session creation:
├─ Agent authenticates → receives JWT
├─ JWT contains: agent_id, roles, permissions, expiry
├─ JWT signed with system key (HS256 or RSA256)
└─ Session logged in access audit

Session lifecycle:
├─ Valid: token not expired, no revocation
├─ Expired: > 1 hour, re-authentication required
├─ Revoked: explicit invalidation (credential rotate, role change)
└─ Refreshed: new token before expiry (within 10 min)

Session validation:
├─ Check signature
├─ Check expiry
├─ Check revocation list
├─ Check source IP (if restricted)
└─ Check permissions for requested action
```

---

## Access Review Schedule

| Review Type | Frequency | Participants | Scope |
|---|---|---|---|
| **Role Audit** | Quarterly | Operations, Security | All role assignments |
| **Permission Audit** | Semi-annual | Security | All permission policies |
| **Access Log Review** | Weekly | Operations | Suspicious access patterns |
| **Revocation Check** | Monthly | Operations | Orphaned access, stale tokens |
| **Policy Update** | Quarterly | Security, Platform | Policy relevance, gaps |

---

## Governance

1. **Principle of Least Privilege** — Every entity has minimum permissions required. No excessive access.
2. **Role-Based Access** — Access is granted through roles, not individually. No ad-hoc permissions.
3. **Default Deny** — All access is denied by default. Explicit allow for authorized access.
4. **Separation of Duties** — No single entity has both admin and audit roles.
5. **Access Revocation** — Access is revoked within 1 hour of role change/termination.
6. **Session Timeout** — Sessions have maximum 1-hour TTL. Inactive sessions expire after 30 minutes.
7. **Access Audit** — Every access attempt (allowed or denied) is logged: entity, resource, action, outcome.
8. **Access Policy Review** — Access policies are reviewed quarterly. Outdated policies are updated.
