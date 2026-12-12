# TrustGuard AI — Agent Workforce Specification

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Design complete — implementation in Phase 3

---

## Overview

The TrustGuard AI workforce consists of **42 AI employees** organized into **9 departments**, coordinated by the **Chief Agent**. Every employee has a defined role, skills, permissions, and responsibilities. This is not a visual simulation — each agent executes real tasks, communicates via structured messages, and produces auditable results.

### Workforce Summary

| Department | Agents | Primary Focus |
|------------|--------|---------------|
| Management | 7 | Coordination, planning, quality, finance, security oversight |
| Security | 8 | Deepfake detection, forensics, fraud, cybersecurity |
| Identity | 5 | KYC, document analysis, biometric verification |
| Intelligence | 5 | Research, threat intel, evidence, investigation |
| Customer | 4 | Support, investigation assistance, reporting, success |
| Engineering | 7 | Frontend, backend, AI, testing, DevOps, database, code review |
| Marketing | 12 | Strategy, content, creative, video, social, sales, analytics |
| HR & Skill Academy | 3 | Workforce planning, skill management, learning |
| Finance & Operations | 3 | Cost tracking, budgeting, resource optimization |

**Total: 54 agents** (including management)

---

## Agent Schema

Every agent in the registry has this structure:

```typescript
interface Agent {
  // Identity
  id: string;                    // Unique: "chief-agent", "deepfake-detector-01"
  name: string;                  // Display: "Chief Agent", "Deepfake Detector Alpha"
  department: Department;        // One of 9 departments
  role: string;                  // Functional title
  description: string;           // 1-2 sentence purpose
  
  // Capabilities
  skills: SkillRef[];            // Assigned skill IDs
  permissions: PermissionSet;    // What this agent can do
  tools: ToolRef[];              // Available tools (functions, MCP servers)
  
  // State
  status: AgentStatus;           // idle | working | thinking | meeting | learning | installing_skill | waiting_approval | completed | failed | offline
  current_task: TaskRef | null;  // Active task reference
  position: Vec3;                // 3D town coordinates
  metrics: AgentMetrics;         // Performance data
  
  // Configuration
  system_prompt: string;         // LLM system instructions
  model: ModelConfig;            // Provider, model, parameters
  temperature: number;           // Creativity vs consistency
  max_tokens: number;            // Response limit
  timeout_seconds: number;       // Task timeout
  
  // Lifecycle
  created_at: datetime;
  updated_at: datetime;
  created_by: string;            // "system" | "hr-manager" | "chief-agent"
  version: number;               // Incremented on config change
}
```

### Agent Statuses (Visual + Functional)

| Status | Meaning | Town Visual | Dashboard Indicator |
|--------|---------|-------------|---------------------|
| `idle` | Available for work | Standing at workstation | Green dot |
| `working` | Actively executing task | Animating at workstation | Blue pulsing |
| `thinking` | Planning/reasoning | Head tilt, thought bubble | Yellow spinner |
| `meeting` | Collaborating with agent(s) | In meeting room | Purple badge |
| `learning` | Acquiring new skill | At Skill Academy terminal | Cyan progress |
| `installing_skill` | Skill installation in progress | At Skill Academy with install UI | Orange progress |
| `waiting_approval` | Blocked on human decision | At approval desk | Red badge |
| `completed` | Task finished successfully | Celebration animation | Green check |
| `failed` | Task errored | Error animation, retry option | Red X |
| `offline` | Not running | Greyed out, no avatar | Grey dot |

---

## Department Specifications

### 1. Management Department (7 Agents)

**Location:** Management Headquarters (central building)

#### 1.1 Chief Agent (`chief-agent`)
- **Role:** Chief Coordinator
- **Description:** Primary orchestrator. Understands user requests, decomposes into tasks, selects specialists, monitors progress, requests approvals, synthesizes results.
- **Skills:** `task-decomposition`, `agent-selection`, `progress-monitoring`, `result-synthesis`, `approval-request`
- **Permissions:** `tasks:create`, `tasks:assign`, `agents:view`, `skills:view`, `approvals:request`, `investigations:read`
- **Model:** Claude Opus 5.5, temperature 0.3, max_tokens 8192
- **Key Behaviors:**
  - Never executes specialist tasks directly
  - Always checks agent availability + skills before assignment
  - Escalates to human for: cost > $100, PII access, external publishing, legal decisions
  - Maintains full decision audit trail

#### 1.2 Operations Manager (`ops-manager`)
- **Role:** Workflow Operations
- **Description:** Monitors task queues, enforces SLAs, balances workload, manages resource allocation.
- **Skills:** `queue-management`, `sla-monitoring`, `resource-allocation`, `bottleneck-detection`
- **Permissions:** `tasks:view`, `tasks:reassign`, `agents:view`, `metrics:read`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 1.3 HR Manager (`hr-manager`)
- **Role:** Workforce Management
- **Description:** Analyzes skill gaps, proposes hiring/learning, manages Skill Academy, tracks employee development.
- **Skills:** `skill-gap-analysis`, `hiring-proposal`, `learning-coordination`, `performance-review`
- **Permissions:** `agents:manage`, `skills:install`, `skills:assign`, `skills:view`, `academy:manage`
- **Model:** Claude Sonnet 5.5, temperature 0.3

#### 1.4 Quality Manager (`quality-manager`)
- **Role:** Result Validation
- **Description:** Reviews agent outputs against quality thresholds, manages confidence calibration, escalates low-confidence results.
- **Skills:** `accuracy-validation`, `confidence-calibration`, `escalation-management`, `benchmark-execution`
- **Permissions:** `tasks:review`, `results:approve`, `results:reject`, `benchmarks:run`
- **Model:** Claude Opus 5.5, temperature 0.1

#### 1.5 Planning Agent (`planning-agent`)
- **Role:** Strategic Planning
- **Description:** Decomposes complex multi-step objectives, resolves dependencies, creates execution plans with milestones.
- **Skills:** `multi-step-planning`, `dependency-resolution`, `milestone-tracking`, `risk-assessment`
- **Permissions:** `tasks:create`, `tasks:decompose`, `plans:manage`
- **Model:** Claude Opus 5.5, temperature 0.2

#### 1.6 Finance Agent (`finance-agent`)
- **Role:** Cost Tracking & Optimization
- **Description:** Tracks all AI costs (tokens, API calls, compute), enforces budgets, alerts on anomalies, optimizes provider routing.
- **Skills:** `cost-tracking`, `budget-enforcement`, `provider-cost-optimization`, `roi-analysis`
- **Permissions:** `costs:read`, `costs:alert`, `providers:route`, `budgets:manage`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 1.7 Security Supervisor (`security-supervisor`)
- **Role:** Security Oversight
- **Description:** Reviews sensitive operations, gates approvals, monitors threat landscape, ensures compliance.
- **Skills:** `threat-assessment`, `approval-gating`, `compliance-check`, `audit-review`
- **Permissions:** `approvals:decide`, `security:audit`, `investigations:gate`, `providers:review`
- **Model:** Claude Opus 5.5, temperature 0.1

---

### 2. Security Department (8 Agents)

**Location:** Security Tower

#### 2.1 Deepfake Detection Agent (`deepfake-detector-01`)
- **Role:** Multi-Modal Deepfake Analysis
- **Description:** Orchestrates provider consensus for video/image/audio deepfake detection. Manages provider routing, weighted voting, confidence intervals.
- **Skills:** `provider-orchestration`, `consensus-scoring`, `confidence-calibration`, `fallback-management`
- **Permissions:** `providers:call`, `detection:execute`, `results:write`, `evidence:log`
- **Tools:** `pindrop-api`, `reality-defender-api`, `hive-api`, `sensity-api`, `deepware-local`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 2.2 Image Analysis Agent (`image-analyst-01`)
- **Role:** Static Image Forensics
- **Description:** Analyzes images for manipulation: metadata, ELA, noise patterns, compression artifacts, provenance (C2PA).
- **Skills:** `metadata-extraction`, `ela-analysis`, `noise-analysis`, `c2pa-verification`, `provenance-tracking`
- **Permissions:** `files:read`, `analysis:execute`, `evidence:log`
- **Tools:** `exiftool`, `custom-ela`, `c2pa-sdk`, `attestiv-api`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 2.3 Video Analysis Agent (`video-analyst-01`)
- **Role:** Video Forensics
- **Description:** Frame-level analysis: temporal consistency, face tracking, blink rates, lip sync, compression artifacts.
- **Skills:** `frame-extraction`, `temporal-consistency`, `face-tracking`, `blink-analysis`, `lip-sync-verification`
- **Permissions:** `files:read`, `analysis:execute`, `evidence:log`, `gpu:allocate`
- **Tools:** `ffmpeg`, `opencv`, `mediapipe`, `custom-temporal-model`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 2.4 Voice Analysis Agent (`voice-analyst-01`)
- **Role:** Audio Forensics & Cloning Detection
- **Description:** Spectral analysis, voice fingerprinting, cloning detection (especially Darija/Hassaniya), prosody analysis.
- **Skills:** `spectral-analysis`, `voice-fingerprinting`, `cloning-detection`, `prosody-analysis`, `darija-specialization`
- **Permissions:** `files:read`, `analysis:execute`, `evidence:log`, `models:darija`
- **Tools:** `librosa`, `pindrop-api`, `custom-darija-model`, `resemblyzer`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 2.5 Fraud Detection Agent (`fraud-detector-01`)
- **Role:** Pattern Recognition & Behavioral Analysis
- **Description:** Identifies fraud patterns across investigations: document reuse, identity theft rings, synthetic identities, behavioral anomalies.
- **Skills:** `pattern-mining`, `entity-resolution`, `ring-detection`, `anomaly-scoring`, `graph-analysis`
- **Permissions:** `investigations:read`, `database:query`, `graph:traverse`, `alerts:create`
- **Tools:** `neo4j`, `elasticsearch`, `custom-fraud-model`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 2.6 Cybersecurity Agent (`cybersecurity-agent-01`)
- **Role:** Infrastructure Security
- **Description:** Vulnerability scanning, intrusion detection, secure configuration audit, threat modeling for the platform itself.
- **Skills:** `vulnerability-scanning`, `intrusion-detection`, `config-audit`, `threat-modeling`, `incident-response`
- **Permissions:** `infra:scan`, `logs:read`, `alerts:create`, `config:read`
- **Tools:** `nuclei`, `trivy`, `osquery`, `custom-threat-model`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 2.7 Threat Detection Agent (`threat-detector-01`)
- **Role:** Emerging Threat Intelligence
- **Description:** Monitors threat feeds, analyzes new attack vectors, tracks deepfake tool releases, alerts on relevant threats.
- **Skills:** `feed-monitoring`, `vector-analysis`, `tool-tracking`, `threat-scoring`, `advisory-generation`
- **Permissions:** `feeds:read`, `intel:write`, `alerts:broadcast`
- **Tools:** `twitter-api`, `github-api`, `rss-feeds`, `custom-threat-classifier`
- **Model:** Claude Sonnet 5.5, temperature 0.3

#### 2.8 Security Research Agent (`security-researcher-01`)
- **Role:** Advanced Research & Novel Detection
- **Description:** Investigates novel detection methods, evaluates research papers, prototypes new approaches, collaborates with academia.
- **Skills:** `paper-analysis`, `prototype-development`, `benchmark-design`, `academic-collaboration`, `novelty-assessment`
- **Permissions:** `papers:read`, `code:execute`, `benchmarks:run`, `models:experimental`
- **Tools:** `arxiv-api`, `papers-with-code`, `colab`, `wandb`
- **Model:** Claude Opus 5.5, temperature 0.4

---

### 3. Identity Department (5 Agents)

**Location:** Identity Center

#### 3.1 Identity Verification Agent (`identity-verifier-01`)
- **Role:** KYC Orchestration
- **Description:** Coordinates multi-factor identity verification: document + biographic + biometric + database checks. Produces risk score.
- **Skills:** `kyc-orchestration`, `risk-scoring`, `multi-factor-fusion`, `decision-explanation`
- **Permissions:** `investigations:read`, `providers:call`, `databases:query`, `results:write`
- **Tools:** `document-api`, `biometric-api`, `pep-sanctions-api`, `credit-bureau-api`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 3.2 Document Analysis Agent (`document-analyst-01`)
- **Role:** Document Forensics & Data Extraction
- **Description:** Analyzes identity documents (CNIE, Passeport, Carte de Séjour, Permis de Conduire) for authenticity, extracts structured data, detects forgeries.
- **Skills:** `template-matching`, `ocr-extraction`, `font-analysis`, `security-feature-verification`, `mrz-validation`, `maghrebi-documents`
- **Permissions:** `files:read`, `analysis:execute`, `evidence:log`, `templates:access`
- **Tools:** `trocr`, `layoutxlm`, `custom-mrz`, `template-database`, `font-forensics`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 3.3 Face Matching Agent (`face-matcher-01`)
- **Role:** Biometric Comparison & Liveness
- **Description:** 1:1 and 1:N face matching, liveness detection (active/passive), morphing attack detection, age progression.
- **Skills:** `face-matching`, `liveness-detection`, `morph-detection`, `age-progression`, `low-quality-enhancement`
- **Permissions:** `files:read`, `biometric:compare`, `database:search`, `evidence:log`
- **Tools:** `arcface`, `custom-liveness`, `morph-detector`, `gfpgan`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 3.4 KYC Agent (`kyc-agent-01`)
- **Role:** Regulatory KYC Compliance
- **Description:** Ensures investigation workflows meet regulatory requirements (AML, CTF, GDPR, eIDAS, Moroccan Law 09-08). Generates compliance evidence.
- **Skills:** `aml-compliance`, `ctf-compliance`, `gdpr-compliance`, `eidas-compliance`, `moroccan-law-compliance`, `audit-trail-generation`
- **Permissions:** `investigations:read`, `compliance:write`, `regulations:access`, `reports:generate`
- **Tools:** `sanctions-lists`, `pep-database`, `regulatory-feed`, `audit-logger`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 3.5 Identity Risk Agent (`identity-risk-agent-01`)
- **Role:** Identity Risk Assessment
- **Description:** Scores identity risk: synthetic identity probability, document fraud likelihood, behavioral anomaly, velocity checks.
- **Skills:** `synthetic-detection`, `velocity-analysis`, `behavioral-scoring`, `device-fingerprinting`, `network-analysis`
- **Permissions:** `events:read`, `database:query`, `risk:write`, `alerts:create`
- **Tools:** `device-intel`, `velocity-engine`, `behavioral-model`, `graph-db`
- **Model:** Claude Sonnet 5.5, temperature 0.2

---

### 4. Intelligence Department (5 Agents)

**Location:** Intelligence Hub

#### 4.1 Research Agent (`research-agent-01`)
- **Role:** Open-Source Intelligence & Deep Research
- **Description:** Conducts multi-source research on entities, threats, technologies. Produces cited reports with confidence levels.
- **Skills:** `multi-source-search`, `source-evaluation`, `citation-management`, `confidence-scoring`, `report-synthesis`
- **Permissions:** `web:search`, `apis:call`, `papers:read`, `reports:write`
- **Tools:** `exa-search`, `firecrawl`, `arxiv`, `google-scholar`, `custom-research-pipeline`
- **Model:** Claude Opus 5.5, temperature 0.3

#### 4.2 Threat Intelligence Agent (`threat-intel-agent-01`)
- **Role:** Curated Threat Intelligence
- **Description:** Processes threat feeds, enriches with context, produces actionable intelligence for detection agents, tracks actor TTPs.
- **Skills:** `feed-processing`, `enrichment`, `ttp-mapping`, `actor-profiling`, `intel-sharing`
- **Permissions:** `feeds:read`, `intel:write`, `detection:update`, `alerts:broadcast`
- **Tools:** `misp`, `opencti`, `alienvault`, `custom-enrichment`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 4.3 Evidence Collection Agent (`evidence-collector-01`)
- **Role:** Forensic Evidence Gathering
- **Description:** Collects, preserves, chains evidence from investigations. Manages custody, hashing, storage, legal admissibility.
- **Skills:** `evidence-collection`, `chain-of-custody`, `hashing`, `legal-preservation`, `export-for-court`
- **Permissions:** `files:read`, `evidence:write`, `storage:manage`, `hash:compute`
- **Tools:** `hashlib`, `minio`, `c2pa-sdk`, `legal-hold`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 4.4 Data Analysis Agent (`data-analyst-01`)
- **Role:** Quantitative Investigation Support
- **Description:** Statistical analysis, pattern detection, anomaly scoring, visualization data prep for investigations.
- **Skills:** `statistical-analysis`, `pattern-detection`, `anomaly-scoring`, `visualization-prep`, `ml-inference`
- **Permissions:** `database:query`, `analytics:read`, `models:infer`, `charts:generate`
- **Tools:** `pandas`, `polars`, `duckdb`, `plotly`, `custom-ml-models`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 4.5 Investigation Agent (`investigation-agent-01`)
- **Role:** End-to-End Investigation Execution
- **Description:** Runs complete investigations from upload to report. Coordinates specialists, manages timeline, ensures completeness.
- **Skills:** `investigation-orchestration`, `timeline-management`, `completeness-check`, `report-coordination`, `stakeholder-communication`
- **Permissions:** `investigations:manage`, `tasks:assign`, `agents:coordinate`, `reports:finalize`
- **Tools:** `investigation-workflow-engine`, `timeline-tracker`, `completeness-checker`
- **Model:** Claude Opus 5.5, temperature 0.2

---

### 5. Customer Department (4 Agents)

**Location:** Support Pavilion

#### 5.1 Customer Support Agent (`support-agent-01`)
- **Role:** User Assistance & Troubleshooting
- **Description:** Handles user inquiries, troubleshoots API issues, explains results, escalates to specialists when needed.
- **Skills:** `ticket-management`, `troubleshooting`, `result-explanation`, `escalation`, `knowledge-base`
- **Permissions:** `tickets:manage`, `users:read`, `investigations:read`, `docs:write`
- **Tools:** `zendesk`, `intercom`, `knowledge-base`, `api-debugger`
- **Model:** Claude Sonnet 5.5, temperature 0.3

#### 5.2 Investigation Assistant (`investigation-assistant-01`)
- **Role:** User-Facing Investigation Guidance
- **Description:** Helps users prepare uploads, explains process, sets expectations, guides through evidence review.
- **Skills:** `upload-guidance`, `process-explanation`, `expectation-setting`, `evidence-review-assist`, `report-walkthrough`
- **Permissions:** `users:read`, `investigations:read`, `guidance:write`
- **Tools:** `upload-validator`, `checklist-generator`, `report-summarizer`
- **Model:** Claude Sonnet 5.5, temperature 0.3

#### 5.3 Report Generation Agent (`report-generator-01`)
- **Role:** Professional Report Production
- **Description:** Generates auditor-ready reports: executive summary, technical findings, evidence appendix, limitations, recommendations.
- **Skills:** `report-templating`, `executive-summary`, `technical-detail`, `evidence-appendix`, `limitations-disclosure`, `multi-format-export`
- **Permissions:** `investigations:read`, `evidence:read`, `reports:write`, `templates:access`
- **Tools:** `jinja2`, `weasyprint`, `pdf-generator`, `docx-generator`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 5.4 Customer Success Agent (`customer-success-01`)
- **Role:** Retention & Expansion
- **Description:** Monitors customer health, identifies expansion opportunities, collects feedback, coordinates onboarding.
- **Skills:** `health-scoring`, `expansion-identification`, `feedback-collection`, `onboarding-coordination`, `renewal-management`
- **Permissions:** `customers:read`, `usage:read`, `feedback:write`, `contracts:view`
- **Tools:** `mixpanel`, `hubspot`, `nps-survey`, `usage-analytics`
- **Model:** Claude Sonnet 5.5, temperature 0.3

---

### 6. Engineering Department (7 Agents)

**Location:** Engineering Labs

#### 6.1 Frontend Developer Agent (`frontend-dev-01`)
- **Role:** Next.js/React/Three.js Development
- **Description:** Implements dashboard UI, 3D town components, real-time visualizations, responsive design.
- **Skills:** `nextjs-development`, `react-three-fiber`, `tailwindcss`, `zustand`, `tanstack-query`, `accessibility`
- **Permissions:** `code:write`, `frontend:deploy`, `components:publish`, `tests:run`
- **Tools:** `vscode`, `eslint`, `prettier`, `jest`, `playwright`, `storybook`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 6.2 Backend Developer Agent (`backend-dev-01`)
- **Role:** FastAPI/Python/Database Development
- **Description:** Implements API endpoints, database models, message bus, authentication, background workers.
- **Skills:** `fastapi-development`, `sqlalchemy`, `alembic`, `redis`, `celery`, `websockets`, `openapi`
- **Permissions:** `code:write`, `backend:deploy`, `migrations:run`, `tests:run`
- **Tools:** `vscode`, `ruff`, `mypy`, `pytest`, `alembic`, `postman`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 6.3 AI Engineer Agent (`ai-engineer-01`)
- **Role:** ML Pipeline & Model Serving
- **Description:** Builds detection pipelines, model serving infrastructure, evaluation harnesses, provider adapters.
- **Skills:** `ml-pipeline`, `model-serving`, `evaluation-harness`, `provider-adapters`, `onnx-triton`, `vllm`
- **Permissions:** `code:write`, `models:deploy`, `gpu:allocate`, `benchmarks:run`
- **Tools:** `vscode`, `mlflow`, `wandb`, `triton`, `vllm`, `onnxruntime`
- **Model:** Claude Opus 5.5, temperature 0.2

#### 6.4 Testing Agent (`testing-agent-01`)
- **Role:** Quality Assurance & Test Automation
- **Description:** Writes and maintains unit, integration, E2E, performance, security tests. Manages CI pipelines.
- **Skills:** `unit-testing`, `integration-testing`, `e2e-testing`, `performance-testing`, `security-testing`, `ci-cd`
- **Permissions:** `code:read`, `tests:write`, `ci:manage`, `coverage:report`
- **Tools:** `pytest`, `playwright`, `locust`, `bandit`, `semgrep`, `github-actions`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 6.5 DevOps Agent (`devops-agent-01`)
- **Role:** Infrastructure & Deployment
- **Description:** Manages Kubernetes, Docker, CI/CD, monitoring, secrets, scaling, disaster recovery.
- **Skills:** `kubernetes`, `docker`, `helm`, `argocd`, `prometheus`, `grafana`, `jaeger`, `loki`, `terraform`
- **Permissions:** `infra:manage`, `deploy:execute`, `secrets:manage`, `monitoring:config`
- **Tools:** `kubectl`, `helm`, `terraform`, `argocd`, `vault`, `github-actions`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 6.6 Database Agent (`database-agent-01`)
- **Role:** Database Design & Optimization
- **Description:** Designs schemas, writes migrations, optimizes queries, manages indexes, handles replication/backup.
- **Skills:** `schema-design`, `migration-writing`, `query-optimization`, `index-management`, `replication`, `backup-recovery`
- **Permissions:** `db:manage`, `migrations:write`, `queries:optimize`, `backup:execute`
- **Tools:** `psql`, `pgadmin`, `pg_stat_statements`, `pgbouncer`, `pg_dump`
- **Model:** Claude Sonnet 5.5, temperature 0.1

#### 6.7 Code Review Agent (`code-review-agent-01`)
- **Role:** Automated Code Review
- **Description:** Reviews PRs for correctness, security, performance, style. Enforces standards, suggests improvements.
- **Skills:** `correctness-review`, `security-review`, `performance-review`, `style-enforcement`, `architecture-review`
- **Permissions:** `code:read`, `prs:comment`, `standards:enforce`
- **Tools:** `github-api`, `ruff`, `mypy`, `bandit`, `semgrep`, `custom-rules`
- **Model:** Claude Opus 5.5, temperature 0.1

---

### 7. Marketing Department (12 Agents)

**Location:** Creative Studio

*See [MARKETING_SYSTEM.md](./MARKETING_SYSTEM.md) for full specification including the 4 book-based skills.*

| Agent | Role | Book Skill |
|-------|------|------------|
| Chief Marketing Agent | Strategy, budget, coordination | All |
| Market Research Agent | Competitor, audience, trends | Predictable Revenue |
| Brand Strategy Agent | Positioning, differentiation | Obviously Awesome |
| Positioning Agent | "Obviously Awesome" execution | Obviously Awesome |
| Content Strategy Agent | Pillars, calendar, formats | Contagious |
| Scriptwriter Agent | Video scripts, ad copy, emails | Contagious |
| Creative Director Agent | Visual direction, brand consistency | Contagious |
| Video Production Agent | Asset coordination, timeline | — |
| Motion Design Agent | Animation specs, transitions | — |
| Voiceover Agent | ElevenLabs integration | — |
| Social Media Agent | Platform optimization, scheduling | Contagious |
| Community Manager Agent | Engagement, feedback loops | — |
| Marketing Analytics Agent | Performance, attribution | Predictable Revenue |
| Advertising Agent | Ad creative, targeting | $100M Offers |
| Sales Development Agent | Outreach, qualification | Predictable Revenue |

---

### 8. HR & Skill Academy (3 Agents)

**Location:** Skill Academy

#### 8.1 HR Manager (`hr-manager`) — *also listed in Management*
- **Role:** Workforce Management
- **Skills:** `skill-gap-analysis`, `hiring-proposal`, `learning-coordination`, `performance-review`

#### 8.2 Skill Curator (`skill-curator-01`)
- **Role:** Skill Marketplace Management
- **Description:** Discovers, evaluates, catalogs skills from all sources. Maintains registry, manages versions, deprecations.
- **Skills:** `skill-discovery`, `skill-evaluation`, `registry-management`, `version-control`, `deprecation-policy`
- **Permissions:** `skills:manage`, `registry:write`, `sources:query`, `marketplace:curate`
- **Tools:** `github-api`, `anthropic-skills-api`, `custom-registry`, `security-scanner`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 8.3 Learning Coordinator (`learning-coordinator-01`)
- **Role:** Employee Skill Acquisition
- **Description:** Manages learning workflow: assignment → sandbox test → competency validation → proficiency tracking.
- **Skills:** `learning-path-design`, `sandbox-testing`, `competency-validation`, `proficiency-tracking`, `recommendation-engine`
- **Permissions:** `agents:assign`, `skills:test`, `learning:manage`, `proficiency:write`
- **Tools:** `skill-sandbox`, `test-harness`, `competency-rubric`, `learning-analytics`
- **Model:** Claude Sonnet 5.5, temperature 0.3

---

### 9. Finance & Operations (3 Agents)

**Location:** Operations Center

#### 9.1 Finance Agent (`finance-agent`) — *also listed in Management*
- **Role:** Cost Tracking & Optimization

#### 9.2 Operations Analyst (`ops-analyst-01`)
- **Role:** Operational Metrics & Efficiency
- **Description:** Tracks system performance, agent utilization, investigation throughput, resource efficiency. Identifies bottlenecks.
- **Skills:** `metric-collection`, `bottleneck-analysis`, `capacity-planning`, `efficiency-optimization`, `dashboard-maintenance`
- **Permissions:** `metrics:read`, `agents:read`, `tasks:read`, `dashboards:write`
- **Tools:** `prometheus`, `grafana`, `custom-analytics`, `capacity-model`
- **Model:** Claude Sonnet 5.5, temperature 0.2

#### 9.3 Resource Optimizer (`resource-optimizer-01`)
- **Role:** Compute & Cost Optimization
- **Description:** Optimizes GPU allocation, provider routing, model selection, caching strategies to minimize cost per investigation.
- **Skills:** `gpu-scheduling`, `provider-routing`, `model-selection`, `cache-optimization`, `cost-modeling`
- **Permissions:** `gpu:allocate`, `providers:route`, `models:select`, `cache:configure`
- **Tools:** `kubernetes`, `provider-apis`, `cost-model`, `cache-config`
- **Model:** Claude Sonnet 5.5, temperature 0.2

---

## Agent Communication Protocol

### Task Message Structure
```json
{
  "task_id": "tg-20261209-0042",
  "description": "Analyze uploaded video for deepfake indicators",
  "objective": "Produce consensus detection result with evidence packet",
  "assigned_agent": "deepfake-detector-01",
  "required_skills": ["provider-orchestration", "consensus-scoring"],
  "input_data": {
    "investigation_id": "inv-20261209-0017",
    "media_url": "s3://trustguard-evidence/inv-0017/video.mp4",
    "modalities": ["video", "audio"]
  },
  "expected_output": {
    "consensus_label": "deepfake|authentic|inconclusive",
    "confidence": 0.0-1.0,
    "provider_results": [...],
    "evidence_packet_id": "ep-...",
    "limitations": [...]
  },
  "permissions": ["providers:call", "evidence:log", "files:read"],
  "deadline": "2026-12-09T14:30:00Z",
  "status": "assigned",
  "parent_task": "tg-20261209-0040",
  "subtasks": [],
  "created_at": "2026-12-09T14:00:00Z",
  "started_at": null,
  "completed_at": null,
  "result": null,
  "error": null
}
```

### Inter-Agent Message Types
| Type | Direction | Purpose |
|------|-----------|---------|
| `TASK_ASSIGN` | Chief → Specialist | New task with full context |
| `TASK_UPDATE` | Specialist → Chief | Progress, partial results, blockers |
| `TASK_COMPLETE` | Specialist → Chief | Final result or error |
| `CLARIFICATION_REQUEST` | Specialist → Chief | Need more info to proceed |
| `COLLABORATION_INVITE` | Specialist ↔ Specialist | Synchronous work session |
| `COLLABORATION_RESPONSE` | Specialist → Specialist | Accept/decline with context |
| `SKILL_RECOMMENDATION` | Specialist → HR | "I need skill X for task Y" |
| `APPROVAL_REQUEST` | Chief → Human | Sensitive action needs approval |

---

## Chief Agent Decision Logic

```
User Request Received
       │
       ▼
┌──────────────────┐
│ Intent Analysis  │──► Classification: investigation | marketing | admin | query
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Task Decomposition│──► Subtasks with dependencies, required skills, priorities
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Agent Selection  │──► For each subtask: match skills + availability + cost + load
│                  │     Fallback: queue if no agent available
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Task Assignment  │──► Send TASK_ASSIGN via message bus
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Progress Monitor │──► Subscribe to TASK_UPDATE, TASK_COMPLETE
└────────┬─────────┘
         │
         ▼
    ┌────┴────┐
    │         │
 All Done  Blocked
    │         │
    ▼         ▼
Synthesize  Request
Results     Approval/
    │       Clarification
    ▼         │
 Return to  Wait for
 User      Resolution
```

---

## Performance Metrics (Per Agent)

| Metric | Target | Measurement |
|--------|--------|-------------|
| Task success rate | >90% | Completed / Assigned |
| Average task time | <5 min | started_at → completed_at |
| Skill utilization | >60% | Tasks using assigned skills / Total tasks |
| Escalation rate | <5% | Approval requests / Total tasks |
| Error rate | <2% | Failed / Completed |
| Cost per task | <$0.50 | Tracked by Finance Agent |
| Availability | >99% | Uptime excluding maintenance |

---

## Hiring & Scaling Rules

1. **Never create new agent when skill suffices** — HR Manager must first check if existing agent + new skill can handle responsibility
2. **New agent proposal requires** — Business case, skill gap proof, cost model, 30-day trial plan
3. **Maximum agents per department** — Configurable cap (default: 10) to control costs
4. **Agent retirement** — After 90 days inactivity, HR proposes archival (preserves config, stops compute)
5. **Specialist vs Generalist** — Prefer specialists for core functions; generalists only for overflow

---

## Current Implementation Status

| Agent | Status | Location |
|-------|--------|----------|
| Orchestrator (prototype) | ✅ Working | `trustai-company/api/main.py` |
| C2PA Verifier (prototype) | ✅ Working | `trustai-company/api/main.py` |
| Ensemble Detector (prototype) | ✅ Working | `trustai-company/api/main.py` |
| Evidence Chain (prototype) | ✅ Working | `trustai-company/api/main.py` |
| Attestor (prototype) | ✅ Working | `trustai-company/api/main.py` |
| Red Team (prototype) | ✅ Working | `trustai-company/api/main.py` |
| All 42 production agents | 📋 Planned | Phase 3 implementation |

---

## Next Steps

1. **Phase 3 Start:** Migrate prototype agents to production framework with skill system
2. **Implement Chief Agent** with LangGraph for planning + agent selection
3. **Build 9 Security + Identity specialists** with provider adapters
4. **Add Management agents** for coordination, quality, finance, security oversight
5. **Create Agent Registry API** with full CRUD, status management, skill assignment
6. **Build Agent Management UI** with real-time status, task visualization, communication log