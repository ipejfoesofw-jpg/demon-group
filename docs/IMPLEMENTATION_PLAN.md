# TrustGuard AI — Implementation Plan

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Active — Phase 1 complete, Phase 2 in progress

---

## Overview

This plan translates the master build prompt into 11 sequential phases with concrete deliverables, acceptance criteria, and dependencies. Each phase builds on the previous one.

**Total Estimated Duration:** 12 weeks (solo founder, ~40 hrs/week)  
**Current Phase:** Phase 2 — Core Platform

---

## Phase Summary

| Phase | Name | Duration | Key Deliverable |
|-------|------|----------|-----------------|
| 1 | Repository & Architecture | ✅ Done | Docs, unified monorepo structure |
| 2 | Core Platform | 2 weeks | Next.js + FastAPI, Auth, DB, Message Bus |
| 3 | First AI Workforce | 2 weeks | Chief Agent + 9 specialists, task system |
| 4 | Investigation System | 2 weeks | Secure uploads, analysis pipeline, reports |
| 5 | HR & Skill Academy | 2 weeks | Skill Registry, sandbox, learning workflow |
| 6 | Virtual Advisory Board | 1 week | 12 advisors, boardroom sessions |
| 7 | Marketing Department | 1 week | 12 agents, 4 book skills, campaigns |
| 8 | Video Production | 1 week | Script→video pipeline, approval |
| 9 | 3D Agent Town | 2 weeks | Three.js town, real-time sync |
| 10 | Final Dashboard | 1 week | Complete analytics, settings, admin |
| 11 | Testing & Deployment | 1 week | Tests, security audit, production deploy |

---

## Phase 1 — Repository & Architecture ✅ COMPLETE

### Completed
- [x] Inspected existing repositories (`trustguard-ai`, `trustai-company`)
- [x] Documented architecture in `docs/ARCHITECTURE.md`
- [x] Created this implementation plan
- [x] Identified reusable components from `trustai-company`:
  - Message Bus with WebSocket
  - 6 agent types (Orchestrator, C2PA, Ensemble, Evidence, Attestor, RedTeam)
  - Dashboard frontend with live visualization
- [x] Created `docs/AGENT_WORKFORCE.md`, `docs/SKILL_SYSTEM.md`, `docs/MARKETING_SYSTEM.md`, `docs/SECURITY_POLICY.md`

### Reusable Assets
| Asset | Source | Integration Notes |
|-------|--------|-------------------|
| Message Bus | `trustai-company/api/main.py` | Extend with persistence, Redis Streams |
| Agent Base Class | `trustai-company/api/main.py` | Add skill support, permissions, departments |
| WebSocket Protocol | `trustai-company/api/main.py` | Add auth, subscriptions, reconnection logic |
| Dashboard UI | `trustai-company/frontend/index.html` | Migrate to Next.js + TypeScript + Tailwind |
| Agent Visualization | `trustai-company/frontend/index.html` | Extend for 3D town data |

---

## Phase 2 — Core Platform (Weeks 1-2)

### Goal
Production-ready monorepo with FastAPI backend, Next.js frontend, PostgreSQL, Redis, authentication, and enhanced message bus.

### Backend Tasks

#### 2.1 Project Structure & Configuration
- [ ] Create monorepo structure per `ARCHITECTURE.md` Section 10
- [ ] `pyproject.toml` with Poetry/FastAPI dependencies
- [ ] `package.json` with Next.js, React Three Fiber, Tailwind, Zustand
- [ ] Shared TypeScript/Python types in `shared/types/`
- [ ] Docker Compose for local dev (PostgreSQL, Redis, MinIO, Backend, Frontend)

#### 2.2 Database Layer
- [ ] SQLAlchemy 2.0 models for all tables (Section 4 of ARCHITECTURE.md)
- [ ] Alembic migration environment
- [ ] Initial migration: users, organizations, departments, agents
- [ ] Second migration: skills, tasks, investigations
- [ ] Third migration: boardroom, marketing, approvals, finance
- [ ] Seed script for development data

#### 2.3 Authentication & Authorization
- [ ] Argon2id password hashing utility
- [ ] JWT access/refresh token generation & validation
- [ ] CSRF protection (double-submit cookie)
- [ ] RBAC middleware with permissions matrix
- [ ] API key management for service-to-service
- [ ] Session management (Redis-backed)

#### 2.4 Message Bus Enhancement
- [ ] Redis Streams for persistent event log
- [ ] PostgreSQL archive for audit trail
- [ ] Dead letter queue with retry logic
- [ ] Event schema validation (Pydantic)
- [ ] WebSocket connection manager with auth
- [ ] Subscription filtering (by agent, department, task, org)

#### 2.5 Agent Registry API
- [ ] CRUD endpoints for agents
- [ ] Department management
- [ ] Agent status transitions (validated)
- [ ] Skill assignment endpoints
- [ ] Position updates for 3D town

#### 2.6 Task Orchestration API
- [ ] Task CRUD with validation
- [ ] Assignment workflow (chief agent → specialist)
- [ ] Subtask decomposition
- [ ] Status transitions with audit trail
- [ ] Result storage & retrieval

### Frontend Tasks

#### 2.7 Next.js Foundation
- [ ] App Router setup with TypeScript
- [ ] Tailwind CSS + design system (colors, spacing, typography)
- [ ] Authentication context & hooks
- [ ] API client with TanStack Query
- [ ] WebSocket hook with reconnection
- [ ] Error boundaries & loading states

#### 2.8 Dashboard Layout
- [ ] Responsive shell (header, sidebar, main, panels)
- [ ] Dark/light mode with CSS variables
- [ ] Navigation: Dashboard, Agents, Investigations, Skills, Boardroom, Marketing, Finance, Settings
- [ ] Real-time connection indicator
- [ ] Global notification toast system

#### 2.9 Agent Management UI
- [ ] Agent list with filters (department, status, skills)
- [ ] Agent detail panel (metrics, current task, skills, history)
- [ ] Agent creation/edit form
- [ ] Skill assignment interface
- [ ] Real-time status updates via WebSocket

### Acceptance Criteria
- [ ] `docker-compose up` starts all services healthy
- [ ] User can register, login, get JWT
- [ ] RBAC enforced on all endpoints
- [ ] WebSocket connects, receives init, stays alive
- [ ] Agent CRUD works end-to-end
- [ ] Task creation & assignment works
- [ ] Events persist to Redis + PostgreSQL
- [ ] Dashboard shows real-time agent updates

---

## Phase 3 — First AI Workforce (Weeks 2-3)

### Goal
Deploy the Chief Agent and 9 specialist agents with real task execution, inter-agent communication, and visible coordination.

### Agent Definitions

#### Management Department
| Agent | Role | Key Skills |
|-------|------|------------|
| Chief Agent | Coordinator | Task decomposition, agent selection, progress tracking, approval requests |
| Operations Manager | Workflow oversight | Queue management, SLA monitoring, resource allocation |
| HR Manager | Workforce management | Skill gap analysis, hiring proposals, learning coordination |
| Quality Manager | Result validation | Accuracy checks, confidence thresholds, escalation |
| Planning Agent | Strategic planning | Multi-step decomposition, dependency resolution |
| Finance Agent | Cost tracking | Token counting, API cost estimation, budget alerts |
| Security Supervisor | Security oversight | Threat assessment, approval gating, audit compliance |

#### Security Department
| Agent | Role | Key Skills |
|-------|------|------------|
| Deepfake Detection Agent | Video/image analysis | Provider orchestration, consensus scoring |
| Image Analysis Agent | Static image forensics | Metadata, ELA, noise analysis, provenance |
| Video Analysis Agent | Video forensics | Frame analysis, temporal consistency |
| Voice Analysis Agent | Audio forensics | Spectral analysis, cloning detection |
| Fraud Detection Agent | Pattern recognition | Behavioral anomalies, document fraud |
| Cybersecurity Agent | Infrastructure security | Vulnerability scanning, intrusion detection |

#### Identity Department
| Agent | Role | Key Skills |
|-------|------|------------|
| Identity Verification Agent | KYC orchestration | Multi-factor verification, risk scoring |
| Document Analysis Agent | Document forensics | OCR, template matching, anomaly detection |
| Face Matching Agent | Biometric comparison | Liveness, 1:N matching, morph detection |

### Implementation Tasks

#### 3.1 Agent Framework Enhancement
- [ ] Extend base `Agent` class with:
  - Skill execution interface
  - Permission checking
  - Cost tracking
  - Structured logging
  - Error handling with retry
- [ ] LangGraph integration for multi-step reasoning
- [ ] Tool calling framework (functions, MCP servers)
- [ ] Memory system (short-term + long-term via pgvector)

#### 3.2 Chief Agent Implementation
- [ ] Request understanding (intent classification)
- [ ] Task decomposition (planning)
- [ ] Agent selection (skill matching, availability, cost)
- [ ] Task assignment with context
- [ ] Progress monitoring (WebSocket subscriptions)
- [ ] Result aggregation & synthesis
- [ ] Approval request generation
- [ ] Final response composition

#### 3.3 Specialist Agent Implementation
- [ ] Security Department agents (6)
- [ ] Identity Department agents (3)
- [ ] Management agents (7)
- [ ] Each with: system prompt, tool definitions, output schemas

#### 3.4 Inter-Agent Communication
- [ ] Structured task messages (per ARCHITECTURE.md)
- [ ] Request/response patterns
- [ ] Event streaming for progress
- [ ] Meeting coordination (synchronous collaboration)

#### 3.5 Agent Management UI
- [ ] Department view with agent cards
- [ ] Task assignment visualization
- [ ] Communication log between agents
- [ ] Chief Agent decision trail
- [ ] Manual override capabilities

### Acceptance Criteria
- [ ] Chief Agent decomposes "analyze this video for deepfakes" into subtasks
- [ ] Correct specialists assigned based on skills
- [ ] Agents execute tasks, report progress via WebSocket
- [ ] Results aggregated into coherent response
- [ ] Approval requested for sensitive actions
- [ ] Full audit trail in database
- [ ] Dashboard shows real-time agent activity

---

## Phase 4 — Investigation System (Weeks 3-4)

### Goal
End-to-end secure investigation workflow: upload → analysis → evidence → report.

### Implementation Tasks

#### 4.1 Secure File Handling
- [ ] Presigned URL upload to MinIO
- [ ] Virus scanning (ClamAV) on upload
- [ ] File type validation (magic bytes + extension)
- [ ] Size limits & quota enforcement
- [ ] Encryption at rest (SSE-KMS equivalent)
- [ ] Automatic cleanup on investigation close

#### 4.2 Investigation Workflow
- [ ] Investigation record creation
- [ ] Chief Agent review & specialist assignment
- [ ] Evidence chain initialization (Merkle tree)
- [ ] Parallel analysis execution
- [ ] Quality Manager review gate
- [ ] Report generation (PDF + JSON)
- [ ] Result delivery (download link, notification)

#### 4.3 Analysis Pipeline
- [ ] Provider adapter interface (unified contract)
- [ ] Implemented adapters: Pindrop, Reality Defender, Hive, Sensity, Attestiv, Deepware, Truepic
- [ ] Consensus engine (weighted voting, confidence intervals)
- [ ] Fallback chain (primary → secondary → local models)
- [ ] Caching for repeated analyses
- [ ] Cost tracking per provider call

#### 4.4 Evidence Management
- [ ] Immutable evidence log (append-only)
- [ ] Merkle root generation per investigation
- [ ] Provenance tracking (source → transformation → result)
- [ ] Heatmap visualization for image/video
- [ ] Explainable flags (font anomaly, blink rate, etc.)

#### 4.5 Report Generation
- [ ] Template-based PDF reports
- [ ] Executive summary + technical details
- [ ] Evidence appendix with hashes
- [ ] Risk score with confidence interval
- [ ] Limitations & uncertainty disclosure
- [ ] Auditor-ready format

#### 4.6 Investigation Dashboard
- [ ] Upload zone with drag-drop
- [ ] Progress tracker (real-time)
- [ ] Evidence viewer
- [ ] Analysis results comparison
- [ ] Report preview & download
- [ ] History & search

### Acceptance Criteria
- [ ] User uploads video → investigation created → specialists assigned
- [ ] All 3 modalities (video, audio, image) analyzed
- [ ] Consensus result with evidence packet
- [ ] Quality Manager can approve/reject
- [ ] PDF report generated with all evidence
- [ ] File securely deleted after retention period
- [ ] Cost tracked per investigation

---

## Phase 5 — HR & Skill Academy (Weeks 4-5)

### Goal
Self-improving workforce: skill discovery, security review, sandbox testing, assignment, learning.

### Implementation Tasks

#### 5.1 Skill Registry
- [ ] Skill CRUD API (name, description, version, source, dependencies, permissions)
- [ ] Skill categorization (detection, analysis, generation, utility, workflow)
- [ ] Version management with changelog
- [ ] Dependency resolution (topological sort)
- [ ] Search & filter (source, category, permissions, status)

#### 5.2 Skill Sources Integration
- [ ] Anthropic Skills API client
- [ ] GitHub search (repos with `claude-skill` topic)
- [ ] Internal skill marketplace
- [ ] MCP server registry
- [ ] Source credibility scoring

#### 5.3 Security Review Pipeline
- [ ] Static analysis (bandit, semgrep, custom rules)
- [ ] Dependency vulnerability scan (OSV, GitHub Advisories)
- [ ] Permission manifest validation
- [ ] Code execution in gVisor sandbox
- [ ] Resource limit enforcement
- [ ] Network egress blocking
- [ ] Automated test suite execution
- [ ] Human review gate for high-risk skills

#### 5.4 Skill Installation & Testing
- [ ] Isolated container per skill install
- [ ] Health check endpoint
- [ ] Integration test harness
- [ ] Performance benchmarks
- [ ] Rollback capability
- [ ] Installation history & audit log

#### 5.5 Employee Learning Workflow
- [ ] Skill gap detection (Chief Agent → HR)
- [ ] Skill recommendation engine
- [ ] Assignment API (agent ↔ skill)
- [ ] Learning simulation (test tasks)
- [ ] Competency validation
- [ ] Skill proficiency tracking

#### 5.6 Skill Academy UI
- [ ] Browse marketplace (categories, search, filters)
- [ ] Skill detail (code, deps, permissions, security report, test results)
- [ ] Install wizard (review → approve → install → test)
- [ ] Assign to agents (drag-drop)
- [ ] Learning dashboard (progress, test results, proficiency)
- [ ] Update notifications

### Acceptance Criteria
- [ ] HR detects missing skill for "analyze Darija voice clone"
- [ ] Searches sources, finds candidate skill
- [ ] Security scan passes, sandbox test passes
- [ ] Skill installed, assigned to Voice Analysis Agent
- [ ] Agent completes learning test, retries original task
- [ ] Full audit trail: source → scan → test → assign → learn

---

## Phase 6 — Virtual Advisory Board (Weeks 5-6)

### Goal
12-seat virtual boardroom for multi-perspective decision making.

### Implementation Tasks

#### 6.1 Roast Room Verification
- [ ] Locate original Roast Room repository
- [ ] Verify license (MIT/Apache-2.0 compatible)
- [ ] Security audit of code & dependencies
- [ ] Test compatibility with our agent architecture
- [ ] Decision: integrate vs. build internal equivalent

#### 6.2 Advisory Board Architecture
- [ ] 12 configurable advisor seats (role, system prompt, expertise areas)
- [ ] Session management (create, invite, conduct, conclude)
- [ ] Opinion collection (parallel, independent)
- [ ] Cross-examination phase (advisors challenge each other)
- [ ] Moderator synthesis (Chief Agent or dedicated)
- [ ] Decision record with rationale

#### 6.3 Advisor Roles (Default Configuration)
| Seat | Role | Focus |
|------|------|-------|
| 1 | CEO & Strategy | Business vision, market positioning |
| 2 | CTO & Technology | Technical feasibility, architecture |
| 3 | Cybersecurity | Threat models, attack vectors |
| 4 | AI Research | Model capabilities, limitations |
| 5 | Fraud Prevention | Fraud patterns, detection gaps |
| 6 | Identity Verification | KYC standards, compliance |
| 7 | Product | User experience, feature priority |
| 8 | Customer Experience | User pain points, adoption barriers |
| 9 | Marketing | Messaging, channels, brand |
| 10 | Sales | Pipeline, pricing, objections |
| 11 | Finance | Unit economics, runway, ROI |
| 12 | Risk & Compliance | Regulatory, legal, ethical |

#### 6.4 Boardroom UI
- [ ] Virtual table visualization
- [ ] Advisor cards (thinking/ready status)
- [ ] Real-time opinion streaming
- [ ] Agreement/disagreement visualization
- [ ] Risk/opportunity matrix
- [ ] Decision recording
- [ ] Session history & search

### Acceptance Criteria
- [ ] User submits "Should we prioritize voice or document detection?"
- [ ] 12 advisors analyze in parallel
- [ ] Each provides independent opinion with evidence
- [ ] Cross-examination reveals conflicts
- [ ] Moderator produces synthesis
- [ ] Decision recorded with full transcript
- [ ] Human approval gate for strategic decisions

---

## Phase 7 — Marketing Department (Weeks 6-7)

### Goal
Full AI marketing team executing campaigns end-to-end.

### Implementation Tasks

#### 7.1 Marketing Agents (12)
| Agent | Role |
|-------|------|
| Chief Marketing Agent | Strategy, budget, coordination |
| Market Research Agent | Competitor, audience, trend analysis |
| Brand Strategy Agent | Positioning, differentiation, messaging |
| Positioning Agent | "Obviously Awesome" framework execution |
| Content Strategy Agent | Content pillars, calendar, formats |
| Scriptwriter Agent | Video scripts, ad copy, emails |
| Creative Director Agent | Visual direction, brand consistency |
| Video Production Agent | Asset coordination, timeline |
| Motion Design Agent | Animation specs, transitions |
| Voiceover Agent | ElevenLabs integration, voice direction |
| Social Media Agent | Platform optimization, scheduling |
| Community Manager Agent | Engagement, feedback loops |
| Marketing Analytics Agent | Performance tracking, attribution |
| Advertising Agent | Ad creative, targeting, optimization |
| Sales Development Agent | Outreach, qualification, handoff |

#### 7.2 Four Book-Based Skills
| Skill | Book | Agents |
|-------|------|--------|
| Positioning Framework | "Obviously Awesome" | Brand Strategy, Market Research, CMO |
| Viral Content Framework | "Contagious" | Content Strategy, Scriptwriter, Social Media, Creative Director |
| Predictable Revenue System | "Predictable Revenue" | Sales Development, Market Research, Analytics |
| Offer Design Framework | "$100M Offers" | Product Advisor, Brand Strategy, Sales, CMO |

#### 7.3 Marketing Workflow Engine
- [ ] Campaign creation (brief → strategy → assets → review → launch)
- [ ] Content calendar with dependencies
- [ ] Asset library (brand, templates, approved media)
- [ ] Approval gates (legal, brand, finance)
- [ ] Publishing integrations (LinkedIn, X, Instagram, TikTok, YouTube)
- [ ] Analytics aggregation (impressions, engagement, conversions)

#### 7.4 Marketing Workspace UI
- [ ] Campaign dashboard (kanban + timeline)
- [ ] Content editor (scripts, storyboards, copy)
- [ ] Asset manager (images, videos, brand guidelines)
- [ ] Approval center (pending, approved, rejected)
- [ ] Analytics dashboard (funnel, cohort, attribution)

### Acceptance Criteria
- [ ] CMO creates "Q1 Deepfake Awareness" campaign
- [ ] Research → Positioning → Content → Production → Review → Publish
- [ ] Each step assigned to correct specialist
- [ ] 4 book skills invoked at appropriate stages
- [ ] Human approves final video before publish
- [ ] Analytics tracked post-publication

---

## Phase 8 — Video Production (Weeks 7-8)

### Goal
Script-to-video pipeline using master-video-prompt.md style (Moves Group adaptation).

### Implementation Tasks

#### 8.1 Production Pipeline
- [ ] Topic selection → Research → Audience → Angle
- [ ] Script writing (with Contagious skill)
- [ ] Storyboard generation (6 panels per reel)
- [ ] Visual direction (TrustGuard brand adaptation)
- [ ] Asset generation (pictograms, icons, backgrounds)
- [ ] Animation (After Effects / Remotion / Rive)
- [ ] Voiceover (ElevenLabs API)
- [ ] Sound design (UI sounds, -14 LUFS)
- [ ] Assembly & export (1080x1920, 60fps, H.264)
- [ ] Caption generation
- [ ] Human approval gate
- [ ] Publishing via authorized integrations

#### 8.2 Creative System (TrustGuard Brand)
- [ ] Color palette: Black/White + TrustGuard Cyan (#00D4FF)
- [ ] Pictogram library (SVG, glowing white stroke)
- [ ] Animation specs: continuous glide, pen line draws, spark bursts
- [ ] Typography: Inter/Space Grotesk, word-by-word sync
- [ ] Sound library: whooshes, pops, thuds, rare chime

#### 8.3 Video Production Workspace
- [ ] Campaign manager
- [ ] Script editor (with Contagious highlights)
- [ ] Storyboard editor (6-panel grid)
- [ ] Asset library (brand-approved only)
- [ ] Production timeline (Gantt)
- [ ] Review & approval center
- [ ] Publishing manager (platform-specific)
- [ ] Analytics dashboard

### Acceptance Criteria
- [ ] 5 reels produced from REEL_SCRIPTS.md
- [ ] Each follows Moves Group specs (black/white, cyan accent, pictograms)
- [ ] ElevenLabs Jessica voice, 1.03-1.08x speed
- [ ] Sound design: UI sounds only, -14 LUFS
- [ ] Human approves each before publish
- [ ] Posted to LinkedIn, X, Instagram, TikTok per schedule
- [ ] Analytics tracked per platform

---

## Phase 9 — 3D Agent Town (Weeks 8-10)

### Goal
Living 3D visualization where every element reflects real backend state.

### Implementation Tasks

#### 9.1 Town Architecture
- [ ] Three.js + React Three Fiber setup
- [ ] Scene graph: ground, buildings, paths, props
- [ ] Camera system (orbit, follow, overview)
- [ ] Lighting (ambient, directional, building accents)
- [ ] Performance budget (60fps, <100 draw calls)

#### 9.2 Department Buildings (9)
| Building | Departments | Visual Style |
|----------|-------------|--------------|
| Management HQ | Management | Central, tallest, glass atrium |
| Security Tower | Security | Fortress-like, scanning animations |
| Identity Center | Identity | Clean, biometric motifs |
| Intelligence Hub | Intelligence | Data flows, radar dome |
| Support Pavilion | Customer | Welcoming, open spaces |
| Engineering Labs | Engineering | Technical, server racks |
| Creative Studio | Marketing | Colorful, motion walls |
| Skill Academy | HR | Library, training pods |
| Operations Center | Finance/Ops | Dashboards, trading floor |

#### 9.3 Agent Avatars
- [ ] Base character system (glowing pictogram style from master-video-prompt)
- [ ] Department-specific variations
- [ ] Status animations: idle, working, thinking, meeting, learning, installing, waiting, offline
- [ ] Pathfinding (A* on navmesh)
- [ ] Interaction system (meetings, skill academy, investigation room)

#### 9.4 Real-Time State Sync
- [ ] WebSocket subscription to agent events
- [ ] Position interpolation (smooth movement)
- [ ] Status-driven animations
- [ ] Task visualization (particles, beams, progress rings)
- [ ] Meeting room occupancy
- [ ] Building activity indicators

#### 9.5 Town UI Integration
- [ ] Mini-map with agent positions
- [ ] Click agent → open detail panel
- [ ] Click building → department dashboard
- [ ] Time controls (live, replay, speed)
- [ ] Camera presets (overview, department, agent follow)

### Acceptance Criteria
- [ ] Town loads in <3s, runs 60fps on mid-range laptop
- [ ] Agent status changes → avatar animation updates in <100ms
- [ ] Task assignment → agent walks to correct building
- [ ] Meeting → two avatars enter meeting room
- [ ] Skill install → avatar enters Skill Academy
- [ ] Investigation → security agents gather at investigation center
- [ ] Dashboard and town show identical data

---

## Phase 10 — Final Dashboard (Weeks 10-11)

### Goal
Complete professional control center with all views polished.

### Views to Complete

| View | Components |
|------|------------|
| **Dashboard Home** | KPI cards, recent activity, alerts, quick actions |
| **Investigations** | List, filters, detail, upload, evidence, reports |
| **Agents** | Department tree, status board, task queue, skills |
| **Skills** | Marketplace, installed, assignments, learning |
| **Boardroom** | Sessions, advisors, decisions, history |
| **Marketing** | Campaigns, calendar, content, assets, analytics |
| **Video Production** | Pipeline, scripts, storyboards, review, publish |
| **Finance** | Cost breakdown, budgets, forecasts, provider costs |
| **Security** | Audit log, approvals, threats, compliance |
| **Settings** | Users, roles, org, integrations, billing |

### Cross-Cutting Features
- [ ] Global search (cmd+k)
- [ ] Keyboard shortcuts
- [ ] Accessibility (WCAG 2.1 AA)
- [ ] Responsive (desktop, tablet, mobile)
- [ ] Dark/light mode persistence
- [ ] Real-time notifications
- [ ] Export (CSV, PDF) on all tables

### Acceptance Criteria
- [ ] All 10 views functional with real data
- [ ] Sub-100ms navigation between views
- [ ] Zero console errors in production build
- [ ] Lighthouse score >90 (performance, accessibility, SEO)
- [ ] Works on Chrome, Firefox, Safari, Edge

---

## Phase 11 — Testing & Deployment (Weeks 11-12)

### Goal
Production-ready system with comprehensive test coverage and secure deployment.

### Testing

#### Unit Tests (Target: 80% coverage)
- [ ] Backend: services, schemas, utilities, agents
- [ ] Frontend: components, hooks, stores, utilities
- [ ] Shared: types, validation, constants

#### Integration Tests
- [ ] API endpoints (happy + error paths)
- [ ] WebSocket flows (connect, subscribe, events, reconnect)
- [ ] Database operations (CRUD, migrations, constraints)
- [ ] Agent task execution (mock LLM, real tools)
- [ ] Skill install pipeline (scan, sandbox, test)
- [ ] Investigation workflow (upload → report)
- [ ] Approval flows (request → decide → notify)

#### E2E Tests (Playwright)
- [ ] User registration → login → create investigation → view report
- [ ] Agent task assignment → execution → result
- [ ] Skill install → assign → agent learns
- [ ] Boardroom session → decision recorded
- [ ] Marketing campaign → content → publish
- [ ] Video production → approval → export

#### Security Tests
- [ ] SAST (bandit, semgrep) in CI
- [ ] DAST (OWASP ZAP) on staging
- [ ] Dependency scan (GitHub Dependabot + OSV)
- [ ] Penetration test (auth bypass, injection, XSS)
- [ ] Skill sandbox escape attempts

#### Performance Tests
- [ ] Load test: 100 concurrent WS connections
- [ ] API latency p99 < 500ms
- [ ] Database query optimization
- [ ] 3D town 60fps with 50 agents

### Deployment

#### Staging
- [ ] Kubernetes namespace with resource quotas
- [ ] Secrets from 1Password
- [ ] TLS via cert-manager
- [ ] Monitoring: Prometheus, Grafana, Jaeger
- [ ] Log aggregation: Loki

#### Production
- [ ] Blue-green deployment
- [ ] Database migration strategy (backward compatible)
- [ ] Rollback procedure (<5 min)
- [ ] Runbook for common incidents
- [ ] On-call rotation

### Acceptance Criteria
- [ ] All test suites pass in CI
- [ ] Security scan: 0 critical, 0 high vulnerabilities
- [ ] Staging deploy successful
- [ ] Production deploy with zero downtime
- [ ] Monitoring alerts configured
- [ ] Runbook documented

---

## Dependencies & Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| LLM API costs exceed budget | High | Token budgets per agent, local model fallback, caching |
| Skill sandbox escape | Critical | gVisor, network deny, resource limits, audit |
| Provider API changes | Medium | Adapter pattern, version pinning, contract tests |
| 3D town performance | Medium | LOD system, frustum culling, instance rendering |
| Single founder velocity | High | Prioritize ruthlessly, automate repetitive tasks |
| Legal/compliance delays | Medium | Engage counsel early, parallel workstreams |

---

## Success Metrics (End of Phase 11)

| Metric | Target |
|--------|--------|
| Investigation completion rate | >95% |
| False positive rate | <2% |
| Average investigation time | <5 min |
| Agent task success rate | >90% |
| Skill install success rate | >80% |
| Dashboard load time | <2s |
| 3D town FPS | 60fps (50 agents) |
| API uptime | 99.9% |
| Security incidents | 0 critical |
| Test coverage | >80% unit, 100% critical paths |

---

## Current Sprint Focus (Week 1)

**Phase 2 — Core Platform**

### This Week (Days 1-5)
| Day | Focus | Deliverable |
|-----|-------|-------------|
| 1 | Monorepo setup, Docker Compose, shared types | Running `docker-compose up` |
| 2 | Database models, migrations, seed data | PostgreSQL schema ready |
| 3 | Auth (JWT, RBAC, CSRF), API key management | Protected endpoints |
| 4 | Message Bus enhancement (Redis Streams, WS auth) | Persistent real-time events |
| 5 | Agent Registry API + basic Next.js dashboard | Agent CRUD in UI |

### Next Week (Days 6-10)
| Day | Focus | Deliverable |
|-----|-------|-------------|
| 6 | Task Orchestration API | Task assignment workflow |
| 7 | Frontend: Agent management UI, real-time updates | Live agent dashboard |
| 8 | Frontend: Investigation upload, WebSocket integration | File upload → event stream |
| 9 | Integration testing, bug fixes | All Phase 2 AC passing |
| 10 | Documentation update, Phase 3 planning | Ready for Phase 3 |

---

## Notes for Implementation

1. **Reuse aggressively** — The `trustai-company` prototype has working message bus, agents, WebSocket, and dashboard. Migrate, don't rewrite.
2. **Type safety first** — Shared types between Python/TypeScript prevent integration bugs.
3. **Real-time by default** — Every state change should emit an event; UI subscribes.
4. **Security in layers** — Sandbox, RBAC, audit, encryption, scanning — defense in depth.
5. **Cost awareness** — Every LLM call tracked, budgeted, cached. Local models for high-volume.
6. **Document as you go** — Update ARCHITECTURE.md, add API docs (OpenAPI), record decisions.