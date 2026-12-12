# TrustGuard AI — Strategic Roadmap

**Based on:** COMPETITOR_BENCHMARK.md + PRODUCT_GAP_ANALYSIS.md  
**Version:** 1.0  
**Date:** 2026-12-10  
**Status:** Living document — update at sprint boundaries

---

## Strategic Vision

> **Build the world's first forensic-first AI agent company** — where deepfake detection, identity verification, and fraud prevention are executed by a visible, auditable, self-improving agent workforce, orchestrated by a Chief Agent that thinks like a security analyst and operates like a platform.

**North Star Metric:** *Investigations completed with court-ready evidence per week*  
**Guardrail Metrics:** Cost per investigation < $50 | Agent availability > 99% | False positive rate < 2% | Time-to-first-result < 5 min

---

## Phase 0: Foundation (Weeks 0-1) — *Current State*

### Completed ✅
- [x] Backend: FastAPI + PostgreSQL + Redis + WebSocket
- [x] Auth: JWT + Argon2id + RBAC (5 roles)
- [x] Message Bus: Redis Streams with WebSocket broadcasting
- [x] 9 Runtime Agents: Chief, C2PA, Ensemble, Evidence, Attestor, RedTeam, Investigator, Marketing, Boardroom
- [x] Pipeline: C2PA → Ensemble → Evidence → Attestation (271+ jobs active)
- [x] Frontend: Next.js 14 + Three.js/R3F + Zustand + Tailwind
- [x] 3D Town Scene: Agent nodes, connections, particles, kinetic words
- [x] Dashboard: Pipeline stats, agent grid, job queues (7 pages)
- [x] Login + Route Groups: (home) for 3D town, (dashboard) for control center

### Known Issues 🔧
- [ ] Frontend dev server port conflicts (3000-3004 occupied)
- [ ] No CI/CD pipeline
- [ ] No automated tests
- [ ] Investigations/RedTeam/Boardroom pages use mock data
- [ ] Attestor agent doesn't produce court-ready reports

---

## Phase 1: Core Pipeline Hardening (Weeks 1-4)

**Theme:** *Make the forensic pipeline production-grade and auditable*

### Sprint 1.1: C2PA Verifier — Manifest Validation (Week 1)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Implement full C2PA manifest parsing (c2pa-rs / c2pa-python) | C2PA Verifier | Parses all claim types, validates signatures, checks trust anchors |
| Signer certificate chain validation | C2PA Verifier | Verifies against Adobe/Apple/Microsoft trust lists |
| Manifest ingredient validation (assertions, thumbnails) | C2PA Verifier | Detects stripped/altered ingredients |
| Unit tests: 50+ test vectors (C2PA conformance suite) | Testing Agent | 100% pass on conformance suite |
| API endpoint: `/runtime/agents/c2pa_verifier/verify` | Backend Dev | Returns structured verification result with confidence |

### Sprint 1.2: Ensemble Detector — Confidence Calibration (Week 2)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Implement temperature scaling / Platt scaling for 7 models | Ensemble Detector | Calibrated confidence matches empirical accuracy (ECE < 0.02) |
| Agreement scoring: N/M voting with weighted models | Ensemble Detector | Outputs consensus label + confidence + per-model votes |
| Adversarial test harness integration (RedTeam) | RedTeam + Ensemble | Runs 8 techniques automatically on each detection |
| Benchmark against NIST MFC / DeepFakeDetection datasets | Testing Agent | Reports AUC, F1, FPR@TPR95 on standard benchmarks |
| Cost tracking per model inference | Finance Agent | Records tokens, latency, GPU-seconds per model |

### Sprint 1.3: Evidence Chain — Legal-Grade Export (Week 3)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| SHA-256 + SHA-3 dual hashing for all entries | Evidence Chain | Immutable hash chain with dual algorithm |
| Merkle tree root generation + proof paths | Evidence Chain | Generates inclusion proofs for any entry |
| Export formats: JSON-LD, PDF/A, XML (court standards) | Evidence Chain | Exports pass PDF/A-2b validation |
| Chain of custody metadata (handler, timestamp, action) | Evidence Chain | Full custody log tamper-evident |
| Integration test: end-to-end pipeline evidence flow | Testing Agent | Single job produces complete evidence package |

### Sprint 1.4: Attestor — Court-Ready Reports (Week 4)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Report template engine (Jinja2 + WeasyPrint) | Attestor | Generates Executive Summary, Technical Findings, Evidence Appendix, Limitations |
| JWT-signed attestation with JWKS endpoint | Attestor | Verifiable by third parties via public keys |
| Confidence intervals + uncertainty quantification | Attestor | Reports 95% CI on all probabilistic outputs |
| Limitations & assumptions disclosure (mandatory) | Attestor | Every report includes standardized limitations section |
| Integration test: full pipeline → attestation | Testing Agent | Single media file → complete court-ready package |

### Phase 1 Engineering Enablers
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| CI/CD pipeline (GitHub Actions) | DevOps Agent | Lint → Typecheck → Unit → Integration → Build → Deploy |
| Pytest + Playwright test suite (80%+ coverage) | Testing Agent | Runs on every PR, blocks merge on failure |
| OpenAPI/Swagger documentation + TypeScript SDK | Backend Dev | `npm install @trustguard/sdk` works |
| Structured logging (JSON) + correlation IDs | DevOps Agent | All logs searchable, traceable across services |
| Health checks + readiness probes for K8s | DevOps Agent | `/health`, `/ready` endpoints for all services |

### Phase 1 Exit Criteria
- [ ] C2PA verification passes C2PA conformance test suite
- [ ] Ensemble detector calibrated (ECE < 0.02) on NIST benchmarks
- [ ] Evidence chain exports valid PDF/A-2b with Merkle proofs
- [ ] Attestor generates complete court-ready report for sample media
- [ ] CI/CD pipeline green on main branch
- [ ] Test coverage > 80% (backend), > 70% (frontend)

---

## Phase 2: Chief Agent + Dashboard + Compliance (Weeks 5-10)

**Theme:** *True orchestration + operational dashboard + enterprise compliance*

### Sprint 2.1: Chief Agent — Intent Analysis & Task Decomposition (Weeks 5-6)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Implement LangGraph-style planner (StateGraph) | Chief Agent | Decomposes "investigate this video" into 10+ subtasks with dependencies |
| Skill-aware agent selection algorithm | Chief Agent | Matches required skills + availability + cost + load |
| Progress monitoring with timeout/escalation | Chief Agent | Detects stalled tasks, reassigns, requests human approval |
| Result synthesis: merges specialist outputs into coherent narrative | Chief Agent | Produces unified investigation report from 5+ agent outputs |
| Human approval gates: cost >$100, PII access, external publish, legal | Chief Agent | Blocks sensitive actions, presents context, logs decision |

### Sprint 2.2: Investigation Management Backend (Weeks 6-7)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Investigation CRUD API (create, read, update, delete) | Backend Dev | RESTful, paginated, filterable by status/date/type |
| Evidence upload (multipart, presigned S3 URLs) | Backend Dev | Supports video/image/audio/doc, validates MIME, streams to MinIO/S3 |
| Findings management (title, description, severity, evidence refs) | Backend Dev | Links findings to evidence entries in chain |
| Investigation timeline (events, agent actions, human actions) | Backend Dev | Immutable event log with timestamps |
| WebSocket real-time updates for investigation progress | Backend Dev | Dashboard receives live updates via `investigation:{id}` topic |

### Sprint 2.3: Dashboard — Real Investigation UI (Weeks 7-8)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Investigation list: search, filter, sort, bulk actions | Frontend Dev | Table with 1000+ rows, virtualized, <100ms interactions |
| Investigation detail: evidence viewer, findings, timeline, report | Frontend Dev | Video player with frame scrub, image zoom, PDF viewer |
| Evidence upload UI: drag-drop, progress, validation feedback | Frontend Dev | Shows upload status, validates before submit |
| Report viewer: executive/technical/evidence tabs, download | Frontend Dev | Renders Attestor report, exports PDF |

### Sprint 2.4: Red Team + Boardroom Backend (Weeks 8-9)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Red Team benchmark scheduling API (cron + manual) | Backend Dev | Schedules recurring benchmarks, stores results history |
| Red Team results comparison (trend analysis, regression detection) | Backend Dev | Detects flip-rate regressions, alerts on threshold breach |
| Boardroom session scheduling + cross-examination log | Backend Dev | Books advisory sessions, records Q&A, decisions |
| WebSocket topics: `redteam`, `boardroom` | Backend Dev | Real-time updates for both |

### Sprint 2.5: GDPR/CCPA Compliance + Cost Tracking (Weeks 9-10)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Data mapping inventory (all PII stores, flows, retention) | Security Supervisor | Complete data map document |
| User data export (JSON) + deletion (right to be forgotten) | Backend Dev | `/api/v1/users/me/export`, `/api/v1/users/me` DELETE |
| Consent management (cookie banner, processing records) | Frontend + Backend | Granular consent, audit trail |
| DPIA template for high-risk processing (deepfake analysis) | Security Supervisor | Completed DPIA document |
| Cost tracking: per-agent, per-task, per-investigation | Finance Agent | Dashboard shows real-time $/investigation, alerts on budget |
| Provider cost routing (cheapest qualified provider per task) | Finance + Chief | Routes to lowest-cost provider meeting quality threshold |

### Phase 2 Exit Criteria
- [ ] Chief Agent decomposes complex requests into executable task graphs
- [ ] Investigation management fully functional (CRUD + evidence + findings + timeline)
- [ ] Dashboard investigates page replaces mock data with live backend
- [ ] Red Team benchmarks run on schedule, results tracked
- [ ] Boardroom sessions schedulable with cross-examination logs
- [ ] GDPR export/deletion working, DPIA complete
- [ ] Cost tracking shows per-investigation breakdown in dashboard

---

## Phase 3: Identity Verification + Agent HR + Marketing Fleet (Weeks 11-20)

**Theme:** *Expand to KYC/AML + agent lifecycle + marketing automation*

### Sprint 3.1: Identity Department Agents (Weeks 11-14)
| Agent | Key Capabilities | Acceptance Criteria |
|-------|------------------|---------------------|
| **Document Analyst** | 5K+ ID templates, OCR (TrOCR/LayoutXLM), MRZ, security features, font forensics, Maghrebi docs | Verifies CNIE, Passeport, Carte de Séjour, Permis de Conduire with >99% accuracy on test set |
| **Face Matcher** | ArcFace + custom liveness (passive), morph detection, age progression, low-quality enhancement | 1:1 verification FAR < 0.1%, FRR < 1%; passive liveness APCER < 5% |
| **Identity Verifier** | KYC orchestration (doc + bio + database), risk scoring, multi-factor fusion, decision explanation | Completes full KYC in <30 sec, produces risk score with reasoning |
| **KYC Agent** | AML/CTF/GDPR/eIDAS/Moroccan Law 09-08 compliance, audit trail generation | Generates compliance evidence package for regulators |
| **Identity Risk Agent** | Synthetic detection, velocity analysis, behavioral scoring, device fingerprinting, network analysis | Flags synthetic identities with >95% precision |

### Sprint 3.2: Reusable Identity / KYA (Weeks 14-16)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Signed digital credentials (W3C VC / JWT-VC) | Identity Verifier + Chief | Issues verifiable credentials for verified identities |
| Agent credentials (KYA) linking AI agents to verified orgs | Identity Verifier + Trulioo parity | Agents present credentials for API access |
| selfie.DONE™-style reusable identity for returning users | Identity Verifier + Jumio parity | Returning users authenticate with selfie only (no ID rescan) |
| Credential revocation + status checking (OCSP/CRL) | Identity Verifier | Real-time revocation checking |

### Sprint 3.3: Skill Academy + Agent HR (Weeks 16-18)
| Component | Capabilities | Acceptance Criteria |
|-----------|--------------|---------------------|
| **Skill Registry** | Discovery (GitHub, Anthropic, custom), evaluation, versioning, deprecation | Searchable catalog with security scanning |
| **Skill Sandbox** | Isolated test execution, competency rubrics, automated validation | Agent learns skill → passes competency test → proficiency recorded |
| **Learning Coordinator** | Learning path design, sandbox testing, proficiency tracking, recommendations | Agents acquire skills autonomously based on task needs |
| **HR Manager** | Skill gap analysis, hiring proposals, performance reviews, workforce planning | Identifies gaps, proposes new agents/skills, tracks development |
| **Agent Performance Reviews** | Monthly reviews, metric-based, peer feedback (agent-to-agent) | All agents have performance history, improvement plans |

### Sprint 3.4: Marketing Agent Fleet (Weeks 18-20)
| Agent | Book Skill | Key Capabilities |
|-------|------------|------------------|
| **Chief Marketing Agent** | All | Strategy, budget, coordination |
| **Market Research Agent** | Predictable Revenue | Competitor, audience, trends |
| **Brand Strategy Agent** | Obviously Awesome | Positioning, differentiation |
| **Positioning Agent** | Obviously Awesome | "Obviously Awesome" execution |
| **Content Strategy Agent** | Contagious | Pillars, calendar, formats |
| **Scriptwriter Agent** | Contagious | Video scripts, ad copy, emails |
| **Creative Director Agent** | Contagious | Visual direction, brand consistency |
| **Video Production Agent** | — | Asset coordination, timeline |
| **Motion Design Agent** | — | Animation specs, transitions |
| **Voiceover Agent** | — | ElevenLabs integration |
| **Social Media Agent** | Contagious | Platform optimization, scheduling |
| **Community Manager Agent** | — | Engagement, feedback loops |
| **Marketing Analytics Agent** | Predictable Revenue | Performance, attribution |
| **Advertising Agent** | $100M Offers | Ad creative, targeting |
| **Sales Development Agent** | Predictable Revenue | Outreach, qualification |

### Sprint 3.5: On-Prem / Private Cloud Deployment (Weeks 18-20)
| Task | Owner | Acceptance Criteria |
|------|-------|---------------------|
| Helm charts for all services (backend, frontend, redis, postgres, minio) | DevOps Agent | `helm install trustguard` deploys full stack |
| Air-gapped installation guide + image tarball | DevOps Agent | Works without internet connectivity |
| BYOC (Bring Your Own Cloud) Terraform modules | DevOps Agent | Deploys to AWS/GCP/Azure customer accounts |
| License management (offline-capable) | DevOps Agent | Validates license without phoning home |

### Phase 3 Exit Criteria
- [ ] All 5 Identity agents operational with >99% doc verification accuracy
- [ ] Reusable identity / KYA credentials issued and verified
- [ ] Skill Academy: agents can discover, install, validate skills autonomously
- [ ] HR Manager conducts performance reviews, identifies skill gaps
- [ ] 12 Marketing agents operational with book-based skills
- [ ] Helm charts deploy full stack to Kind/K3s/local K8s
- [ ] Air-gapped installation documented and tested

---

## Phase 4: Video Production + Sales + Advanced Compliance (Weeks 21+)

**Theme:** *Content automation + revenue engine + enterprise trust*

### Sprint 4.1: Video Production Pipeline (Weeks 21-24)
| Component | Capabilities | Acceptance Criteria |
|-----------|--------------|---------------------|
| **Video Production Agent** | Asset coordination, timeline management, render orchestration | Produces 9:16 reels from script → final render automatically |
| **Motion Design Agent** | Animation specs, transitions, After Effects / Remotion templates | Generates motion specs implementable by remotion |
| **Voiceover Agent** | ElevenLabs integration, voice cloning, multi-language, prosody control | Generates broadcast-quality VO in 10+ languages |
| **Creative Director Agent** | Brand consistency, visual QA, approval workflow | Enforces brand guidelines across all assets |

### Sprint 4.2: Sales Development Agent (Weeks 24-26)
| Capability | Acceptance Criteria |
|------------|---------------------|
| Lead enrichment (LinkedIn, Crunchbase, Apollo) | Enriches 1000 leads/day with verified contact info |
| Personalized outreach (email, LinkedIn, X) | Generates unique messages per prospect using voice model |
| Meeting scheduling (Calendly integration) | Books qualified meetings autonomously |
| Pipeline forecasting (ML-based) | Predicts quarterly revenue within 15% accuracy |

### Sprint 4.3: SOC 2 Type II + ISO 27001 Preparation (Weeks 26-32)
| Milestone | Owner | Target |
|-----------|-------|--------|
| Policy library (100+ policies) | Security Supervisor | Week 28 |
| Control implementation (access, encryption, logging, IR) | DevOps + Security | Week 30 |
| Internal audit readiness | Security Supervisor | Week 30 |
| SOC 2 Type I audit | External auditor | Week 32 |
| SOC 2 Type II observation period (6 months) | Security Supervisor | Month 6-12 |
| ISO 27001 certification | Security Supervisor | Month 12-18 |

---

## Resource Allocation (Target Team)

| Role | Phase 1 | Phase 2 | Phase 3 | Phase 4 | Notes |
|------|---------|---------|---------|---------|-------|
| **Founder/CEO** | 20% | 30% | 30% | 40% | Strategy, fundraising, hiring |
| **Technical Co-founder** | 100% | 100% | 80% | 60% | Architecture, Chief Agent, ML |
| **ML Engineer** | 100% | 80% | 100% | 80% | Detection models, provider adapters |
| **Backend Dev** | 100% | 100% | 100% | 80% | API, message bus, agents |
| **Frontend Dev** | 100% | 100% | 80% | 60% | 3D Town, Dashboard, UI |
| **DevOps Agent** | 100% | 100% | 100% | 100% | CI/CD, K8s, security, observability |
| **Testing Agent** | 100% | 80% | 80% | 60% | Test harness, evals, benchmarks |
| **AI Engineer** | 50% | 80% | 100% | 100% | Agent framework, orchestration |
| **Security Supervisor** | 20% | 50% | 80% | 100% | Compliance, pentest, audit |
| **Marketing Agents (fleet)** | 0% | 20% | 100% | 100% | Content, video, sales, community |

---

## Budget Estimates (Monthly, USD)

| Category | Phase 1 | Phase 2 | Phase 3 | Phase 4 |
|----------|---------|---------|---------|---------|
| **Compute (GPU/CPU)** | $3,000 | $5,000 | $12,000 | $20,000 |
| **API Providers (detection, identity)** | $1,000 | $3,000 | $8,000 | $15,000 |
| **Infrastructure (K8s, DB, Redis, MinIO)** | $500 | $1,000 | $3,000 | $5,000 |
| **SaaS (GitHub, Linear, Notion, monitoring)** | $300 | $500 | $1,000 | $2,000 |
| **Compliance (auditors, tools)** | $0 | $5,000 | $15,000 | $30,000 |
| **Total/Month** | ~$4,800 | ~$14,500 | ~$39,000 | ~$72,000 |
| **Runway (at $500K)** | 104 mo | 34 mo | 13 mo | 7 mo |

---

## Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Detection accuracy below enterprise threshold | Medium | High | Continuous benchmarking, ensemble diversification, human review fallback |
| Chief Agent hallucination in task decomposition | Medium | High | Structured output validation, approval gates, audit logging |
| Competitor launches 3D agent visualization | Low | Medium | Patent spatial computing UX, move fast on differentiation |
| SOC 2 audit delays fundraising | Medium | High | Start policy work Phase 2, engage auditor early |
| GPU cost overruns | High | Medium | Finance Agent cost governance, provider routing, caching |
| Key hire (Technical Co-founder) not found | Medium | High | Founder covers Phase 1-2, use contractors, advisor network |
| Regulation changes (EU AI Act, deepfake laws) | Medium | High | Legal advisor monitoring, modular compliance architecture |

---

## Success Metrics by Phase

| Metric | Phase 1 Target | Phase 2 Target | Phase 3 Target | Phase 4 Target |
|--------|----------------|----------------|----------------|----------------|
| **Detection AUC (NIST)** | >0.98 | >0.99 | >0.995 | >0.998 |
| **False Positive Rate** | <5% | <2% | <1% | <0.5% |
| **Time-to-Result (median)** | <2 min | <90 sec | <60 sec | <30 sec |
| **Cost per Investigation** | <$100 | <$50 | <$25 | <$10 |
| **Agent Availability** | >95% | >99% | >99.5% | >99.9% |
| **Investigations/Week** | 10 | 100 | 1,000 | 10,000 |
| **Court-Ready Report Rate** | 100% | 100% | 100% | 100% |
| **Customer NPS** | N/A | >30 | >50 | >70 |
| **ARR** | $0 | $100K | $1M | $10M |

---

## Immediate Next Actions (This Week)

1. [ ] **Sprint 1.1 kickoff**: C2PA Verifier — implement c2pa-python integration
2. [ ] **CI/CD setup**: GitHub Actions workflow (lint → typecheck → test → build)
3. [ ] **Test infrastructure**: Pytest + Playwright + pytest-asyncio configured
4. [ ] **OpenAPI spec**: Generate and publish TypeScript SDK
5. [ ] **Structured logging**: Add correlation IDs, JSON format, Loki/Grafana
6. [ ] **Fix frontend port conflict**: Configure fixed port 3000 in package.json
7. [ ] **Connect Investigations page**: Replace mock data with live API calls

---

## Decision Log

| Date | Decision | Rationale | Revisit |
|------|----------|-----------|---------|
| 2026-12-10 | Custom Chief Agent vs LangGraph | Full control over orchestration logic, forensic audit trail | Phase 2 review |
| 2026-12-10 | Redis Streams vs Kafka | Lower ops complexity, sufficient for current scale | Phase 3 if >10K msg/sec |
| 2026-12-10 | Three.js/R3F for 3D Town | Best React integration, performant, mature ecosystem | Phase 4 if WebGPU needed |
| 2026-12-10 | PostgreSQL + Redis (no vector DB yet) | Simplicity; pgvector available if needed | Phase 3 for embeddings |
| 2026-12-10 | Argon2id for passwords | OWASP recommended, memory-hard, future-proof | N/A |

---

*This roadmap is a living document. Update at sprint boundaries based on velocity, learnings, and market feedback. The goal is not to follow the plan perfectly, but to make optimal decisions at each junction.*