# TrustGuard AI — System Architecture

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Living document — updated with each phase

---

## 1. High-Level Overview

TrustGuard AI is a dual-experience platform:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         TRUSTGUARD AI PLATFORM                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ┌─────────────────────────┐         ┌─────────────────────────┐          │
│   │    AI AGENT TOWN        │ ◄──────►│  PROFESSIONAL CONTROL   │          │
│   │   (3D Visualization)    │  Real-  │      CENTER             │          │
│   │                         │  time   │   (Dashboard)           │          │
│   │ • 3D Town (Three.js)    │  Sync   │                         │          │
│   │ • Agent Avatars         │         │ • Investigations        │          │
│   │ • Department Buildings  │         │ • Employee Management   │          │
│   │ • Real-time Activity    │         │ • Skill Academy         │          │
│   │ • Meeting Visualization │         │ • Boardroom             │          │
│   └─────────────────────────┘         │ • Marketing Workspace   │          │
│                                       │ • Finance & Analytics   │          │
│                                       └─────────────────────────┘          │
│                                                  │                          │
│                                                  ▼                          │
│                                    ┌─────────────────────────┐             │
│                                    │      SHARED BACKEND      │             │
│                                    │                          │             │
│                                    │ • FastAPI + WebSocket    │             │
│                                    │ • PostgreSQL + Redis     │             │
│                                    │ • Message Bus            │             │
│                                    │ • Agent Registry         │             │
│                                    │ • Task Orchestration     │             │
│                                    │ • Skill Registry         │             │
│                                    │ • Audit & Event Log      │             │
│                                    └─────────────────────────┘             │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Core Principle
**The town is not a disconnected animation.** Every visual element in the 3D town reflects real backend state:
- Agent position/status → Real task assignment
- Building activity → Actual department workload
- Meeting rooms → Active inter-agent communication
- Skill Academy → Real skill installation events

---

## 2. Technology Stack

### Frontend (Dashboard + Town)
| Layer | Technology | Purpose |
|-------|------------|---------|
| Framework | Next.js 14 (App Router) | React framework with SSR |
| Language | TypeScript | Type safety |
| Styling | Tailwind CSS + CSS Variables | Design system, dark/light mode |
| 3D Graphics | React Three Fiber + Three.js | Agent Town rendering |
| State | Zustand + TanStack Query | Client state + server state |
| Real-time | Native WebSocket + Socket.io fallback | Live updates |
| Charts | Recharts | Analytics dashboards |
| Forms | React Hook Form + Zod | Validation |

### Backend
| Layer | Technology | Purpose |
|-------|------------|---------|
| API Framework | FastAPI | High-performance async API |
| Language | Python 3.11+ | ML ecosystem compatibility |
| ORM | SQLAlchemy 2.0 + Alembic | Database models & migrations |
| Database | PostgreSQL 15+ | Primary data store |
| Cache/Queue | Redis 7+ | Caching, pub/sub, task queue |
| Object Storage | MinIO (S3-compatible) | File uploads, evidence, videos |
| Auth | Argon2 + JWT + CSRF | Secure authentication |
| Monitoring | OpenTelemetry + Prometheus | Observability |
| Task Queue | Celery + Redis | Background processing |

### AI/ML Layer
| Component | Technology | Purpose |
|-----------|------------|---------|
| Agent Framework | LangGraph | Multi-agent orchestration |
| LLM Provider | Anthropic Claude (primary) | Reasoning, planning |
| Local Models | Ollama / vLLM | Cost-sensitive tasks |
| Embeddings | sentence-transformers | Semantic search |
| Vector DB | pgvector (PostgreSQL) | RAG, memory |
| Detection | Provider adapters (Pindrop, Reality Defender, Hive, etc.) | Multi-modal detection |

### Infrastructure
| Component | Technology |
|-----------|------------|
| Containerization | Docker + Docker Compose (dev), Kubernetes (prod) |
| CI/CD | GitHub Actions |
| Secrets | 1Password CLI / AWS Secrets Manager |
| DNS/SSL | Cloudflare |
| Hosting | Railway / Fly.io / Hetzner (cost-optimized) |

---

## 3. System Components

### 3.1 Message Bus (Event Backbone)
The central nervous system connecting all components.

```python
# Core message types
MessageType = Enum(
    TASK_START, TASK_COMPLETE, TASK_FAILED,
    AGENT_STATUS_CHANGE, SKILL_INSTALLED, SKILL_ASSIGNED,
    INVESTIGATION_CREATED, INVESTIGATION_UPDATED,
    BOARDROOM_SESSION_START, ADVISOR_OPINION,
    MARKETING_CAMPAIGN_EVENT, VIDEO_PRODUCTION_STAGE,
    APPROVAL_REQUESTED, APPROVAL_GRANTED, APPROVAL_DENIED,
    AUDIT_LOG, METRIC_UPDATE, HEARTBEAT
)
```

**Properties:**
- At-least-once delivery
- Persistent history (Redis Streams + PostgreSQL archive)
- WebSocket broadcast for real-time UI
- Dead letter queue for failed deliveries

### 3.2 Agent Registry
Central directory of all AI employees.

```python
Agent = {
    id: str,
    name: str,
    department: Department,
    role: str,
    description: str,
    skills: List[SkillRef],
    permissions: PermissionSet,
    status: AgentStatus,  # idle | working | thinking | meeting | learning | installing_skill | waiting_approval | completed | failed | offline
    current_task: Optional[TaskRef],
    position: Vec3,  # For 3D town
    metadata: Dict,
    created_at: datetime,
    updated_at: datetime
}
```

### 3.3 Task Orchestration
Structured task management with full traceability.

```python
Task = {
    id: str,
    description: str,
    objective: str,
    assigned_agent: AgentRef,
    required_skills: List[SkillRef],
    input_data: Dict,
    expected_output: Dict,
    permissions: PermissionSet,
    deadline: Optional[datetime],
    status: TaskStatus,  # pending | assigned | in_progress | review | completed | failed | cancelled
    result: Optional[Dict],
    error: Optional[str],
    parent_task: Optional[TaskRef],
    subtasks: List[TaskRef],
    created_at: datetime,
    started_at: Optional[datetime],
    completed_at: Optional[datetime],
    audit_trail: List[TaskEvent]
}
```

### 3.4 Skill System
See [SKILL_SYSTEM.md](./SKILL_SYSTEM.md) for full specification.

### 3.5 Investigation Workflow
See [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) Phase 4 for details.

---

## 4. Data Models (PostgreSQL)

### Core Tables
```sql
-- Users & Organizations
CREATE TABLE users (...);
CREATE TABLE organizations (...);
CREATE TABLE organization_members (...);

-- Departments & Agents
CREATE TABLE departments (...);
CREATE TABLE agents (...);
CREATE TABLE agent_skills (...);

-- Skills
CREATE TABLE skills (...);
CREATE TABLE skill_versions (...);
CREATE TABLE skill_installations (...);
CREATE TABLE skill_registry (...);

-- Tasks & Workflows
CREATE TABLE tasks (...);
CREATE TABLE task_assignments (...);
CREATE TABLE task_events (...);

-- Investigations
CREATE TABLE investigations (...);
CREATE TABLE evidence (...);
CREATE TABLE analysis_results (...);
CREATE TABLE reports (...);

-- Boardroom
CREATE TABLE boardroom_sessions (...);
CREATE TABLE advisor_opinions (...);

-- Marketing
CREATE TABLE marketing_campaigns (...);
CREATE TABLE content_items (...);
CREATE TABLE video_productions (...);

-- Approvals & Audit
CREATE TABLE approvals (...);
CREATE TABLE audit_logs (...);

-- Finance
CREATE TABLE usage_records (...);
CREATE TABLE cost_records (...);
CREATE TABLE budgets (...);
```

---

## 5. API Design

### REST Endpoints (FastAPI)
| Resource | Endpoints |
|----------|-----------|
| Agents | `GET/POST /api/agents`, `GET/PATCH/DELETE /api/agents/{id}` |
| Tasks | `GET/POST /api/tasks`, `GET/PATCH /api/tasks/{id}`, `POST /api/tasks/{id}/assign` |
| Skills | `GET/POST /api/skills`, `GET/PATCH /api/skills/{id}`, `POST /api/skills/{id}/install` |
| Investigations | `GET/POST /api/investigations`, `GET/PATCH /api/investigations/{id}`, `POST /api/investigations/{id}/upload` |
| Boardroom | `GET/POST /api/boardroom/sessions`, `POST /api/boardroom/sessions/{id}/opinions` |
| Marketing | `GET/POST /api/marketing/campaigns`, `GET/PATCH /api/marketing/content/{id}` |
| Approvals | `GET/POST /api/approvals`, `PATCH /api/approvals/{id}/decide` |
| Analytics | `GET /api/analytics/agents`, `GET /api/analytics/costs`, `GET /api/analytics/investigations` |

### WebSocket Events
```typescript
// Client → Server
interface ClientMessage {
  type: 'subscribe' | 'unsubscribe' | 'ping' | 'agent_action' | 'task_action';
  payload: any;
}

// Server → Client
interface ServerMessage {
  type: 'init' | 'agent_update' | 'task_update' | 'investigation_update' 
       | 'boardroom_update' | 'marketing_update' | 'approval_update' 
       | 'metric_update' | 'log_entry' | 'error' | 'pong';
  payload: any;
  timestamp: number;
}
```

---

## 6. Real-Time Architecture

```
┌─────────────┐     WebSocket      ┌─────────────┐
│   Browser   │ ◄─────────────────► │   FastAPI   │
│  (Dashboard)│     /ws            │  (Backend)  │
└─────────────┘                    └──────┬──────┘
                                          │
                    ┌─────────────────────┼─────────────────────┐
                    ▼                     ▼                     ▼
            ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
            │  Message    │       │   Agent     │       │  Database   │
            │    Bus      │◄─────►│  Workers    │       │  (PostgreSQL)│
            │  (Redis)    │       │ (Celery)    │       │             │
            └─────────────┘       └─────────────┘       └─────────────┘
                    │                     │
                    ▼                     ▼
            ┌─────────────┐       ┌─────────────┐
            │  Town       │       │  Skills     │
            │  Renderer   │       │  Sandbox    │
            │ (Three.js)  │       │  (Isolated) │
            └─────────────┘       └─────────────┘
```

**Connection Lifecycle:**
1. Client connects → `/ws` with JWT
2. Server validates → sends `init` with full state
3. Server subscribes client to relevant Redis channels
4. Backend events → Redis pub/sub → WebSocket → Client
5. Client actions → WebSocket → Message Bus → Workers
6. Heartbeat every 30s, reconnect on disconnect

---

## 7. Security Architecture

### Authentication
- Argon2id password hashing
- JWT access tokens (15 min) + refresh tokens (7 days)
- CSRF protection via double-submit cookie
- Device fingerprinting for anomaly detection

### Authorization (RBAC + ABAC)
```
Roles: super_admin | org_admin | manager | analyst | viewer
Permissions: 
  - investigations:read, investigations:write, investigations:delete
  - agents:manage, agents:view
  - skills:install, skills:assign, skills:view
  - approvals:request, approvals:decide
  - marketing:create, marketing:publish
  - finance:view, finance:manage
  - settings:manage
```

### Data Protection
- Encryption at rest (AES-256 via PostgreSQL TDE)
- Encryption in transit (TLS 1.3)
- Field-level encryption for PII (pgcrypto)
- Secure file uploads: presigned URLs, virus scanning, type validation
- Audit logging on all sensitive operations

### Skill Sandbox
- Skills run in isolated containers (gVisor / Firecracker)
- Network egress blocked by default
- Resource limits (CPU, memory, disk, time)
- Capability-based permissions (file_read, api_call, db_query)
- Security scan on install (bandit, semgrep, dependency check)

---

## 8. Deployment Architecture

### Development
```yaml
# docker-compose.yml
services:
  postgres: ...
  redis: ...
  minio: ...
  backend: ...
  frontend: ...
  label-studio: ...
  ollama: ...
```

### Production (Kubernetes)
```yaml
# Key deployments
- backend-api (HPA: 3-20 replicas)
- frontend (static, CDN)
- celery-workers (HPA: 2-50 replicas)
- celery-beat (singleton)
- postgres (primary + replica)
- redis (cluster)
- minio (distributed)
- monitoring (Prometheus, Grafana, Jaeger)
```

---

## 9. Observability

### Metrics (Prometheus)
- **Business:** investigations_completed, detection_accuracy, false_positive_rate, revenue
- **System:** request_latency, error_rate, queue_depth, worker_utilization
- **Agent:** tasks_per_agent, skill_usage, agent_availability
- **Cost:** llm_tokens, api_calls, storage_gb, compute_hours

### Logging
- Structured JSON logs (OpenTelemetry)
- Correlation IDs across services
- Log levels: DEBUG, INFO, WARN, ERROR
- Retention: 30 days hot, 1 year cold

### Tracing
- OpenTelemetry spans for all API requests
- Agent task execution traces
- Database query spans
- External API call spans

---

## 10. Development Standards

### Code Organization
```
trustguard-ai/
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI routes
│   │   ├── core/          # Config, security, database
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── workers/       # Celery tasks
│   │   ├── agents/        # LangGraph agents
│   │   ├── skills/        # Skill system
│   │   └── websocket/     # WS handlers
│   ├── tests/
│   └── alembic/
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js App Router pages
│   │   ├── components/    # React components
│   │   ├── hooks/         # Custom hooks
│   │   ├── lib/           # Utilities, API client
│   │   ├── stores/        # Zustand stores
│   │   ├── town/          # 3D town components
│   │   └── styles/        # Tailwind, globals
│   └── public/
├── shared/
│   ├── types/             # Shared TypeScript/Python types
│   └── constants/
├── docs/
└── docker-compose.yml
```

### Git Workflow
- Main branch: `main` (protected)
- Feature branches: `feat/<scope>-<description>`
- Fix branches: `fix/<scope>-<description>`
- PR required for all changes
- CI: lint, type-check, test, build
- Conventional commits

---

## 11. Current Implementation Status

| Component | Status | Location |
|-----------|--------|----------|
| Message Bus | ✅ Working | `trustai-company/api/main.py` |
| Agent Base Classes | ✅ Working | `trustai-company/api/main.py` |
| 6 Core Agents | ✅ Working | `trustai-company/api/main.py` |
| WebSocket Server | ✅ Working | `trustai-company/api/main.py` |
| Dashboard Frontend | ✅ Working | `trustai-company/frontend/index.html` |
| Agent Visualization | ✅ Working | `trustai-company/frontend/index.html` |
| Live Activity Log | ✅ Working | `trustai-company/frontend/index.html` |
| PostgreSQL Models | 📋 Planned | — |
| Skill System | 📋 Planned | — |
| Investigation Workflow | 📋 Planned | — |
| Boardroom | 📋 Planned | — |
| Marketing Workspace | 📋 Planned | — |
| 3D Agent Town (Three.js) | 📋 Planned | — |
| Next.js Dashboard | 📋 Planned | — |
| Authentication | 📋 Planned | — |
| Approval System | 📋 Planned | — |

---

## 12. Next Steps (Priority Order)

1. **Phase 2 — Core Platform** (Week 1-2)
   - Migrate to Next.js + FastAPI monorepo
   - Implement PostgreSQL models + migrations
   - Add authentication & RBAC
   - Enhance message bus with persistence

2. **Phase 3 — First Working AI Workforce** (Week 2-3)
   - Chief Agent + Management employees
   - Security & Identity department agents
   - Real task assignment & communication
   - Agent-to-agent messaging UI

3. **Phase 4 — Investigation System** (Week 3-4)
   - Secure file upload & processing
   - Analysis pipeline integration
   - Evidence management
   - Report generation

4. **Phase 5 — HR & Skill Academy** (Week 4-5)
   - Skill Registry CRUD
   - Security scanning pipeline
   - Sandbox installation
   - Employee learning workflow

5. **Phase 6 — Virtual Advisory Board** (Week 5-6)
   - Roast Room verification
   - 12 advisor seats
   - Session management

6. **Phase 7 — Marketing Department** (Week 6-7)
   - 12 marketing agents
   - 4 book-based skills
   - Campaign workspace

7. **Phase 8 — Video Production** (Week 7-8)
   - Script/storyboard workflow
   - Asset pipeline
   - Review & approval

8. **Phase 9 — 3D Agent Town** (Week 8-10)
   - Three.js town implementation
   - Building + avatar system
   - Real-time state sync

9. **Phase 10 — Final Dashboard** (Week 10-11)
   - Complete all dashboard views
   - Analytics & finance
   - Settings & admin

10. **Phase 11 — Testing & Deploy** (Week 11-12)
    - Unit + integration tests
    - Security audit
    - Production deployment