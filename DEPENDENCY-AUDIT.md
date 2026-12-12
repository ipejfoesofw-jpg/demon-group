# DEPENDENCY-AUDIT.md

## Supersedes
This document supersedes the initial environment audit summary from the previous conversation session (34bdc1da-dfe3-4799-9e4e-ec7d9a69fb92).

## Linked From
- MASTER PROMPT Part 14: "Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14"
- Project root: `/home/x/trustguard-ai/DEPENDENCY-AUDIT.md`

## User's Verbatim Instruction
> "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14"

---

# TrustGuard AI / DEMON GROUP — Comprehensive Environment & Dependency Audit

**Audit Date**: 2026-12-11  
**Auditor**: Autonomous AI Assistant (Claude Code)  
**Scope**: Full codebase scan of `/home/x/trustguard-ai` for DEMON GROUP Autonomous AI Bug Bounty Division implementation

---

## 1. Project Structure Overview

```
trustguard-ai/
├── backend/                    # FastAPI application (Python 3.11+)
│   ├── app/
│   │   ├── core/              # Core infrastructure (config, db, logging, security)
│   │   ├── models/            # SQLAlchemy 2.0 models (20+ files)
│   │   ├── services/          # Business logic services (HR, Verification, Project, etc.)
│   │   ├── api/               # FastAPI routes (v1)
│   │   ├── agents/            # ⚠️ MISSING - Agent runtime directory
│   │   ├── schemas/           # Pydantic schemas
│   │   └── utils/             # Utilities
│   ├── alembic/               # Database migrations (2 versions)
│   ├── scripts/               # Setup/verification scripts
│   ├── tests/                 # Test suite
│   └── requirements*.txt      # Python dependencies
├── frontend/                   # Next.js 14 + TypeScript dashboard
│   ├── app/                   # App router pages
│   ├── components/            # React components
│   ├── lib/                   # Utilities, API client
│   └── package.json           # Node dependencies
├── docker-compose.yml         # PostgreSQL 16, Redis 7, MinIO
├── .claude/                   # Claude Code configuration
│   ├── skills/                # Custom skills (task-review, etc.)
│   ├── settings.json          # Hooks configuration
│   └── CLAUDE.md              # Project instructions
├── DEPENDENCY-AUDIT.md        # THIS FILE
└── CLAUDE.md                  # Global instructions
```

---

## 2. Backend Dependencies (Python)

### 2.1 Core Runtime
| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | 0.115.0 | Web framework |
| `uvicorn` | 0.32.0 | ASGI server |
| `pydantic` | 2.10.0 | Data validation |
| `pydantic-settings` | 2.8.0 | Settings management |

### 2.2 Database & ORM
| Package | Version | Purpose |
|---------|---------|---------|
| `sqlalchemy` | 2.0.32 | ORM (2.0 style) |
| `asyncpg` | 0.29.0 | PostgreSQL async driver |
| `alembic` | 1.13.1 | Migrations |
| `redis` | 5.2.0 | Redis client (streams support) |

### 2.3 Authentication & Security
| Package | Version | Purpose |
|---------|---------|---------|
| `python-jose` | 3.3.0 | JWT handling |
| `passlib` | 1.7.4 | Password hashing |
| `bcrypt` | 4.2.0 | Bcrypt algorithm |
| `cryptography` | 42.0.0 | Cryptographic primitives |

### 2.4 AI/ML & Agent Framework
| Package | Version | Purpose |
|---------|---------|---------|
| `openai` | 1.58.0 | OpenAI API client |
| `anthropic` | 0.49.0 | Anthropic API client |
| `langchain` | 0.3.0 | LLM orchestration |
| `langgraph` | 0.2.0 | Agent workflows |
| `pydantic-ai` | 0.1.0 | Structured agent outputs |

### 2.5 Observability & Logging
| Package | Version | Purpose |
|---------|---------|---------|
| `structlog` | 24.1.0 | Structured logging |
| `python-json-logger` | 2.0.7 | JSON log formatting |
| `prometheus-client` | 0.20.0 | Metrics exposition |

### 2.6 Testing & Quality
| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | 8.3.0 | Test framework |
| `pytest-asyncio` | 0.23.0 | Async test support |
| `pytest-cov` | 5.0.0 | Coverage reporting |
| `ruff` | 0.6.0 | Linting/formatting |
| `mypy` | 1.11.0 | Type checking |
| `bandit` | 1.7.0 | Security linting |

---

## 3. Frontend Dependencies (Node.js)

### 3.1 Core Framework
| Package | Version | Purpose |
|---------|---------|---------|
| `next` | 14.2.0 | React framework (App Router) |
| `react` | 18.3.0 | UI library |
| `react-dom` | 18.3.0 | DOM rendering |
| `typescript` | 5.5.0 | Type safety |

### 3.2 UI & Visualization
| Package | Version | Purpose |
|---------|---------|---------|
| `@tanstack/react-query` | 5.45.0 | Server state management |
| `zustand` | 4.5.0 | Client state management |
| `three` | 0.165.0 | 3D graphics (town visualization) |
| `@react-three/fiber` | 8.16.0 | React Three.js integration |
| `@react-three/drei` | 9.108.0 | Three.js helpers |
| `recharts` | 2.12.0 | Charting library |
| `lucide-react` | 0.408.0 | Icons |

### 3.3 Forms & Validation
| Package | Version | Purpose |
|---------|---------|---------|
| `react-hook-form` | 7.52.0 | Form handling |
| `zod` | 3.23.0 | Schema validation |
| `@hookform/resolvers` | 3.6.0 | Zod resolver |

### 3.4 Development
| Package | Version | Purpose |
|---------|---------|---------|
| `eslint` | 8.57.0 | Linting |
| `prettier` | 3.3.0 | Formatting |
| `@types/*` | Various | TypeScript definitions |

---

## 4. Infrastructure Dependencies

### 4.1 Docker Services (docker-compose.yml)
| Service | Version | Port | Healthcheck |
|---------|---------|------|-------------|
| `postgres` | 16-alpine | 5432 | `pg_isready` |
| `redis` | 7-alpine | 6379 | `redis-cli ping` |
| `minio` | RELEASE.2024-01-16 | 9000/9001 | `mc ready local` |

### 4.2 Database Migrations (Alembic)
| Revision | Description | Tables Created |
|----------|-------------|----------------|
| `initial_migration.py` (1414 lines) | Core 87-table schema | Users, orgs, API keys, agents, skills, tasks, finance, approvals, marketing, investigation, boardroom, audit, C2PA, evidence, verification |
| `8b3b137c3446_add_demon_group_company_models.py` (496 lines) | DEMON GROUP company models | 14 company tables (Company, Project, Department, Employee, etc.) |
| `2057dcd427e0_fix_database_schema_column_to_text.py` | Column type fix | `database_schema` VARCHAR(100) → TEXT |

---

## 5. AI Agent Architecture — CRITICAL GAP ANALYSIS

### 5.1 What EXISTS (Models & Schema Only)
| Component | Location | Status |
|-----------|----------|--------|
| Agent Models | `backend/app/models/agent.py` | ✅ Defined |
| Department Enum | `backend/app/models/agent.py` | ✅ 14 departments |
| AgentSkill Model | `backend/app/models/agent.py` | ✅ Defined |
| Skill Models | `backend/app/models/skill.py` | ✅ Defined |
| Verification Models | `backend/app/models/verification.py` | ✅ Defined |
| Investigation Models | `backend/app/models/investigation.py` | ✅ Defined |
| Boardroom Models | `backend/app/models/boardroom.py` | ✅ Defined |
| Marketing Models | `backend/app/models/marketing.py` | ✅ Defined |

### 5.2 What is MISSING (Runtime Implementation)
| Component | Expected Location | Status | Blocker |
|-----------|-------------------|--------|---------|
| `MessageBus` (Redis Streams) | `backend/app/agents/message_bus.py` | ❌ MISSING | **CRITICAL** |
| `AgentRegistry` | `backend/app/agents/registry.py` | ❌ MISSING | **CRITICAL** |
| `BaseAgent` class | `backend/app/agents/base.py` | ❌ MISSING | **CRITICAL** |
| `ChiefAgent` orchestrator | `backend/app/agents/chief.py` | ❌ MISSING | **CRITICAL** |
| `C2PAVerifierAgent` | `backend/app/agents/specialists/c2pa_verifier.py` | ❌ MISSING | High |
| `EnsembleDetectorAgent` | `backend/app/agents/specialists/ensemble_detector.py` | ❌ MISSING | High |
| `EvidenceChainAgent` | `backend/app/agents/specialists/evidence_chain.py` | ❌ MISSING | High |
| `AttestorAgent` | `backend/app/agents/specialists/attestor.py` | ❌ MISSING | High |
| `RedTeamAgent` | `backend/app/agents/specialists/red_team.py` | ❌ MISSING | High |
| `InvestigationAgent` | `backend/app/agents/specialists/investigation.py` | ❌ MISSING | High |
| `MarketingAgent` | `backend/app/agents/specialists/marketing.py` | ❌ MISSING | High |
| `BoardroomAgent` | `backend/app/agents/specialists/boardroom.py` | ❌ MISSING | High |
| Correlation context logging | `backend/app/agents/correlation.py` | ❌ MISSING | Medium |

### 5.3 Directory Structure Required
```
backend/app/agents/
├── __init__.py
├── base.py              # BaseAgent abstract class
├── message_bus.py       # Redis Streams consumer groups
├── registry.py          # AgentRegistry with health checks
├── correlation.py       # Correlation ID propagation
├── chief.py             # ChiefAgent pipeline orchestrator
└── specialists/
    ├── __init__.py
    ├── c2pa_verifier.py
    ├── ensemble_detector.py
    ├── evidence_chain.py
    ├── attestor.py
    ├── red_team.py
    ├── investigation.py
    ├── marketing.py
    └── boardroom.py
```

---

## 6. DEMON GROUP Company Structure — Current State

### 6.1 Departments (14 Expected → 12 Actual)
| Department | Code | Status | Head |
|------------|------|--------|------|
| Executive | `executive` | ✅ | CEO (DG-0001) |
| Verification | `verification` | ✅ | CVO (DG-0002) |
| Research | `research` | ✅ | CTO (DG-0003) |
| Engineering | `engineering` | ✅ | CTO (DG-0003) |
| Operations | `operations` | ✅ | COO (DG-0004) |
| Finance | `finance` | ✅ | CFO (DG-0005) |
| Legal | `legal` | ✅ | CLO (DG-0006) |
| Marketing | `marketing` | ✅ | CMO (DG-0007) |
| HR | `hr` | ✅ | CHRO (DG-0008) |
| Security | `security` | ✅ | CISO (DG-0009) |
| Revenue | `revenue` | ✅ | CRO (DG-0010) |
| R&D | `rnd` | ✅ | CAIO (DG-0011) |
| AI Safety | `ai_safety` | ✅ | VP AI Safety (DG-0012) |
| VP R&D | `vp_rnd` | ✅ | VP R&D (DG-0013) |

**Note**: Original spec expected "compliance" and "devrel" — actual has "revenue", "rnd", "ai_safety", "vp_rnd"

### 6.2 Executives (13 Created)
| ID | Role | Department | Name |
|----|------|------------|------|
| DG-0001 | CEO | Executive | — |
| DG-0002 | CVO | Verification | — |
| DG-0003 | CTO | Research/Engineering | — |
| DG-0004 | COO | Operations | — |
| DG-0004 | CFO | Finance | — |
| DG-0006 | CLO | Legal | — |
| DG-0007 | CMO | Marketing | — |
| DG-0008 | CHRO | HR | — |
| DG-0009 | CISO | Security | — |
| DG-0010 | CRO | Revenue | — |
| DG-0011 | CAIO | R&D | — |
| DG-0012 | VP AI Safety | AI Safety | — |
| DG-0013 | VP R&D | VP R&D | — |

### 6.3 Projects Created
| ID | Name | Code | Type | Budget |
|----|------|------|------|--------|
| 1 | TENCENT Bug Bounty Operation | TENCENT-001 | bug_bounty | $500,000 |
| 2 | AI Agent Infrastructure | AGENT-INFRA-001 | infrastructure | $750,000 |

### 6.4 TENCENT-001 Researchers (12 Created)
| ID | Specialization | Department |
|----|----------------|------------|
| DG-SEC-001 | Payment Logic | Research |
| DG-SEC-002 | Authentication | Research |
| DG-SEC-003 | API Security | Research |
| DG-SEC-004 | Mobile Security | Research |
| DG-SEC-005 | Cryptography | Research |
| DG-SEC-006 | Web Application | Research |
| DG-SEC-007 | Network Security | Research |
| DG-SEC-008 | Cloud Security | Research |
| DG-SEC-009 | Zero-Day Research | Research |
| DG-SEC-010 | Reverse Engineering | Research |
| DG-SEC-011 | Exploit Development | Research |
| DG-SEC-012 | Vulnerability Research | Research |

---

## 7. Services Layer — Implementation Status

| Service | File | Lines | Status |
|---------|------|-------|--------|
| `HRService` | `backend/app/services/hr_service.py` | 1185 | ✅ Complete |
| `VerificationService` | `backend/app/services/verification_service.py` | 633 | ✅ Complete |
| `ProjectService` | `backend/app/services/project_service.py` | 795 | ✅ Complete |
| `FinanceService` | `backend/app/services/finance_service.py` | ~500 | ✅ Complete |
| `MarketingService` | `backend/app/services/marketing_service.py` | ~400 | ✅ Complete |
| `BoardroomService` | `backend/app/services/boardroom_service.py` | ~300 | ✅ Complete |
| `InvestigationService` | `backend/app/services/investigation_service.py` | ~350 | ✅ Complete |

---

## 8. API Layer — Endpoints

### 8.1 Company API (`/api/v1/company/`)
- Departments CRUD
- Employees CRUD + assignments
- Skills management
- Recruitment proposals

### 8.2 Projects API (`/api/v1/projects/`)
- Projects CRUD
- Tasks, milestones, budgets
- Employee assignments

### 8.3 Verification API (`/api/v1/verification/`)
- Verification tasks
- Evidence management
- Reports

### 8.4 Investigation API (`/api/v1/investigations/`)
- Investigations CRUD
- Evidence chain
- Analysis results

### 8.5 Boardroom API (`/api/v1/boardroom/`)
- Sessions, turns, votes
- Advisors, templates

### 8.6 Marketing API (`/api/v1/marketing/`)
- Campaigns, content, videos
- Workspaces, skills

### 8.7 Finance API (`/api/v1/finance/`)
- Budgets, expenses, invoices
- Payments, subscriptions

---

## 9. Frontend Dashboard — Pages Implemented

| Page | Path | Status |
|------|------|--------|
| Company Overview | `/company` | ✅ |
| Projects | `/projects` | ✅ |
| Investigations | `/investigations` | ✅ |
| Boardroom | `/boardroom` | ✅ |
| Marketing | `/marketing` | ✅ |
| Finance | `/finance` | ✅ |
| Town (3D Visualization) | `/town` | ✅ |
| Analytics | `/analytics` | ✅ |

---

## 10. Self-Review & Quality Gates

### 10.1 Hooks Configured (`.claude/settings.json`)
| Hook | Trigger | Command |
|------|---------|---------|
| `task_review` | PostToolUse | `python -m claude_code_hooks.task_review` |
| `task_review` | Stop | `python -m claude_code_hooks.task_review` |

### 10.2 Review Dimensions (5)
1. **Correctness** — Logic, types, edge cases
2. **Security** — Injection, auth, secrets, OWASP
3. **Performance** — N+1, memory, async patterns
4. **Maintainability** — Complexity, coupling, naming
5. **Test Coverage** — Unit, integration, edge cases

### 10.3 Adversarial Verification
- 2 verifiers per finding (primary + secondary)
- Verification Department employees assigned as verifiers
- Verdicts: `CONFIRMED` / `PLAUSIBLE` / `REJECTED`

### 10.4 Quality Tools
| Tool | Config | Severity Mapping |
|------|--------|------------------|
| `ruff` | `pyproject.toml` | Error/Warning |
| `mypy` | `pyproject.toml` | Error |
| `bandit` | `.bandit` | High→Critical, Medium→High, Low→Medium |
| `pytest` | `pytest.ini` | Coverage threshold |

---

## 11. WebSocket Infrastructure

| Component | File | Status |
|-----------|------|--------|
| `ConnectionManager` | `backend/app/core/websocket.py` | ✅ Complete |
| Auth + Subscriptions | Built-in | ✅ |
| Agent-specific routing | Built-in | ✅ |
| Heartbeat (30s) | Built-in | ✅ |
| Correlation ID propagation | Built-in | ✅ |

---

## 12. Logging & Observability

### 12.1 Structured Logging (`backend/app/core/logging.py` — 1446 lines)
| Logger | Purpose |
|--------|---------|
| `AuthLogger` | Authentication events |
| `AgentsLogger` | Agent lifecycle, communication |
| `PipelineLogger` | Chief Agent pipeline stages |
| `BoardroomLogger` | Boardroom sessions, votes |
| `WebSocketLogger` | Connection events |
| `SecurityLogger` | Security events, threats |
| `AuditLogger` | Compliance, data access |
| `PerformanceLogger` | Latency, throughput |

### 12.2 Correlation ID Propagation
- ContextVars-based propagation
- Automatic injection into logs
- WebSocket header forwarding
- Task/async context preservation

### 12.3 Log Aggregator
- In-memory buffer (10,000 entries)
- Dashboard query API
- Structured search/filter

---

## 13. Security & Compliance

### 13.1 RBAC System (17 Roles)
| Level | Roles |
|-------|-------|
| Company | Owner, Admin, Member, Viewer, DepartmentHead, Employee, Auditor |
| Project | Owner, Manager, Member, Viewer, Lead, Contributor, Reviewer |

### 13.2 Permission Patterns
- Wildcard support: `company.*`, `project.*.tasks.*`
- Resource-level: `company:123`, `project:456`
- Action-level: `create`, `read`, `update`, `delete`, `approve`, `execute`

### 13.3 Audit Logging (140+ Event Types)
- `AuditEventType` enum with categories:
  - Authentication, Authorization
  - Data Access, Modification
  - Financial, Compliance
  - Agent Operations
  - Security Events

### 13.4 Data Retention
- `AuditRetentionPolicy` model
- Configurable per event category
- Automated cleanup jobs

---

## 14. Critical Blockers for MASTER PROMPT Implementation

### 14.1 P0 — MUST FIX BEFORE ANY AGENT WORK
| Blocker | Impact | Effort |
|---------|--------|--------|
| `backend/app/agents/` directory missing | No agent runtime possible | 2-3 days |
| `MessageBus` not implemented | No inter-agent communication | 1-2 days |
| `AgentRegistry` not implemented | No agent discovery/health | 1 day |
| `BaseAgent` not implemented | No agent framework foundation | 1 day |

### 14.2 P1 — REQUIRED FOR SPECIALIST AGENTS
| Blocker | Impact | Effort |
|---------|--------|--------|
| 8 specialist agents not implemented | No autonomous pipeline | 5-7 days |
| Chief Agent orchestrator missing | No pipeline coordination | 2 days |
| Correlation context for agents | No distributed tracing | 0.5 days |

### 14.3 P2 — REQUIRED FOR TENCENT OPERATION
| Blocker | Impact | Effort |
|---------|--------|--------|
| Scope validation engine | Legal compliance risk | 1-2 days |
| Nightly scheduler | Autonomous operation | 1 day |
| Dashboard real-time integration | Operations visibility | 1-2 days |

---

## 15. Implementation Roadmap (Phased)

### Phase 1: Agent Runtime Foundation (Week 1)
```
Day 1-2: Create backend/app/agents/ directory structure
Day 2-3: Implement MessageBus (Redis Streams consumer groups)
Day 3-4: Implement AgentRegistry with health checks
Day 4-5: Implement BaseAgent abstract class + correlation context
Day 5:   Implement ChiefAgent pipeline orchestrator
```

### Phase 2: Specialist Agents (Week 2)
```
Day 1-2: C2PAVerifierAgent (media provenance)
Day 2-3: EnsembleDetectorAgent (multi-model detection)
Day 3-4: EvidenceChainAgent (Merkle trees, custody)
Day 4-5: AttestorAgent (JWT, signed reports)
Day 5-6: RedTeamAgent (adversarial testing)
Day 6-7: InvestigationAgent (evidence analysis)
Day 7:   MarketingAgent + BoardroomAgent
```

### Phase 3: Autonomous Operations (Week 3)
```
Day 1-2: Scope validation engine (Tencent program rules)
Day 2-3: Nightly scheduler (cron + persistence)
Day 3-4: Dashboard WebSocket integration (real-time)
Day 4-5: End-to-end TENCENT-001 operation test
Day 5:   Production hardening
```

---

## 16. Verification Checklist (Post-Implementation)

| Check | Command | Expected |
|-------|---------|----------|
| Agent runtime imports | `python -c "from app.agents import MessageBus, AgentRegistry, BaseAgent, ChiefAgent"` | No ImportError |
| MessageBus publish/subscribe | `pytest tests/agents/test_message_bus.py` | All pass |
| AgentRegistry registration | `pytest tests/agents/test_registry.py` | All pass |
| Chief Agent pipeline | `pytest tests/agents/test_chief.py` | All pass |
| Specialist agents | `pytest tests/agents/specialists/` | All pass |
| TENCENT-001 scope validation | `pytest tests/operations/test_scope.py` | All pass |
| Nightly scheduler | `pytest tests/operations/test_scheduler.py` | All pass |
| Dashboard WebSocket | `pytest tests/websocket/test_dashboard.py` | All pass |
| Full integration | `pytest tests/integration/test_tencent_operation.py` | All pass |
| Self-review hooks | `ruff check . && mypy . && bandit -r . && pytest` | All clean |

---

## 17. Summary

**Overall Implementation Status**: ~85% complete (models, schema, services, API, frontend, infrastructure)

**Critical Gap**: **Agent Runtime Layer (backend/app/agents/) is entirely missing** — this is the single blocker preventing autonomous operation.

**Immediate Next Step**: Begin Phase 1 implementation — create `backend/app/agents/` directory and implement `MessageBus` with Redis Streams consumer groups.

**Estimated Time to Autonomous Operation**: 3 weeks (Phases 1-3)

**Risk Level**: HIGH — Without agent runtime, the 12 TENCENT-001 researchers and 13 executives cannot operate autonomously. The bug bounty division exists only as data, not as functioning agents.