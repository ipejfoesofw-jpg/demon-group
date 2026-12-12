# TrustGuard AI — Skill System Specification

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Design complete — implementation in Phase 5

---

## Overview

The Skill System enables the TrustGuard AI workforce to **grow capabilities dynamically**. When the Chief Agent encounters a task requiring a capability no current employee has, the HR system discovers, validates, installs, and assigns the missing skill — or proposes a new specialist hire.

### Core Philosophy

> **Skills ≠ Tools ≠ MCP Servers ≠ Workflows ≠ Employees**

| Concept | Definition | Example |
|---------|------------|---------|
| **Skill** | Reusable knowledge/capability an agent learns | "Darija voice cloning detection" |
| **Tool** | External action/function an agent can call | `pindrop_api.analyze(audio)` |
| **MCP Server** | External service exposing tools/resources | Pindrop MCP server with 5 tools |
| **Workflow** | Sequenced tasks across multiple agents | "Investigation: upload → analyze → report" |
| **Employee** | AI agent with role, skills, permissions, identity | `voice-analyst-01` |

**Critical Rule:** Never label a GitHub repo, MCP server, or integration as a "skill" without extracting the actual reusable capability.

---

## Skill Lifecycle

```
DISCOVERY → EVALUATION → SECURITY REVIEW → SANDBOX TEST → REGISTRY → ASSIGNMENT → LEARNING → PRODUCTION
    │            │              │               │           │           │          │           │
    ▼            ▼              ▼               ▼           ▼           ▼          ▼           ▼
  Sources    Criteria      Static +       Isolated      Skill       Agent      Competency   Live task
  (GitHub,   (relevance,  Dynamic        Container     Registered  Assigned   Validated    Execution
   Anthropic, quality,     Analysis       (gVisor)      in DB       to Agent   via Tests    with Skill
   Internal)  license,     (bandit,                              
   Marketplace maintenance) semgrep,                                
                     osv,                                
                     license)
```

---

## Skill Registry Schema

```sql
CREATE TABLE skills (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(255) NOT NULL,
    description     TEXT NOT NULL,
    version         VARCHAR(50) NOT NULL,           -- SemVer
    source_url      VARCHAR(500),                   -- GitHub, Anthropic, internal
    source_type     VARCHAR(50) NOT NULL,           -- github | anthropic | internal | marketplace | mcp
    category        VARCHAR(50) NOT NULL,           -- detection | analysis | generation | utility | workflow
    subcategory     VARCHAR(100),                   -- e.g., "voice-cloning", "document-forensics"
    
    -- Code & Dependencies
    code_repo       VARCHAR(500),                   -- If source_type = github
    entry_point     VARCHAR(255),                   -- Main function/class
    dependencies    JSONB DEFAULT '[]',             -- [{"name": "requests", "version": ">=2.31"}]
    python_version  VARCHAR(20) DEFAULT '>=3.11',
    
    -- Permissions & Security
    required_permissions JSONB DEFAULT '[]',        -- ["files:read", "providers:call", "network:egress"]
    risk_level      VARCHAR(20) DEFAULT 'low',      -- low | medium | high | critical
    security_scan   JSONB,                          -- Bandit, semgrep, OSV results
    sandbox_test    JSONB,                          -- Test results from isolated run
    
    -- Lifecycle
    status          VARCHAR(30) DEFAULT 'discovered', -- discovered | evaluating | scanning | testing | approved | rejected | deprecated
    installed_at    TIMESTAMPTZ,
    installed_by    UUID REFERENCES users(id),
    approved_by     UUID REFERENCES users(id),
    deprecated_at   TIMESTAMPTZ,
    deprecation_reason TEXT,
    
    -- Assignment
    assigned_agents UUID[] DEFAULT '{}',            -- Agent IDs with this skill
    
    -- Metadata
    tags            TEXT[] DEFAULT '{}',
    documentation   TEXT,
    examples        JSONB DEFAULT '[]',
    test_cases      JSONB DEFAULT '[]',
    evaluation_criteria JSONB DEFAULT '{}',
    
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE skill_versions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id        UUID REFERENCES skills(id) ON DELETE CASCADE,
    version         VARCHAR(50) NOT NULL,
    changelog       TEXT,
    security_scan   JSONB,
    sandbox_test    JSONB,
    status          VARCHAR(30) DEFAULT 'pending',  -- pending | approved | rejected
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE skill_installations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    skill_id        UUID REFERENCES skills(id),
    agent_id        UUID REFERENCES agents(id),
    status          VARCHAR(30) DEFAULT 'pending',  -- pending | installing | testing | active | failed | rolled_back
    container_id    VARCHAR(100),                   -- gVisor container ID
    test_results    JSONB,
    proficiency_score DECIMAL(3,2),                -- 0.00 - 1.00
    installed_at    TIMESTAMPTZ DEFAULT NOW(),
    activated_at    TIMESTAMPTZ,
    rolled_back_at  TIMESTAMPTZ
);
```

---

## Skill Sources

### 1. Anthropic Official Skills
- **API:** `https://api.anthropic.com/v1/skills` (hypothetical)
- **Discovery:** List, search, filter by category
- **License:** Anthropic Skills License (review per skill)
- **Trust Level:** High (vendor-supported)

### 2. GitHub Repositories
- **Search:** Topics `claude-skill`, `anthropic-skill`, `ai-agent-skill`
- **Filters:** Stars > 10, recent activity, license (MIT/Apache-2.0), security policy
- **Evaluation:** README quality, test coverage, maintenance, issue response
- **Trust Level:** Variable (requires full security review)

### 3. Internal TrustGuard Skills
- **Source:** `trustguard-ai/internal-skills/` (private repo)
- **Categories:** Book-based marketing skills, proprietary detection methods
- **Trust Level:** High (internal control)
- **Versioning:** Monorepo with semantic releases

### 4. Approved Skill Marketplaces
- **Future:** Curated marketplace with vetting
- **Current:** Manual review only

### 5. MCP Servers (Not Skills!)
- **Distinction:** MCP servers expose tools; skills are learned capabilities
- **Integration:** Skills can *use* MCP servers as tools
- **Registry:** Separate `mcp_servers` table with capability mapping

---

## Security Review Pipeline

### Stage 1: Static Analysis (Automated)
```python
# Bandit - Python security linting
bandit -r skill_code/ -f json -o bandit_report.json

# Semgrep - Pattern-based security rules
semgrep --config=auto --config=p/security-audit skill_code/ --json=semgrep_report.json

# Custom rules for agent skills
semgrep --config=trustguard/rules/skill-security.yaml skill_code/
```

**Checks:**
- No `eval`, `exec`, `compile` with user input
- No unrestricted file system access
- No network egress without explicit permission
- No subprocess/shell execution
- No dynamic imports from untrusted sources
- No credential handling (secrets via injected env only)

### Stage 2: Dependency Vulnerability Scan
```python
# OSV (Open Source Vulnerabilities)
pip-audit --format=json --output=osv_report.json

# GitHub Advisory Database
gh api /repos/{owner}/{repo}/dependabot/alerts

# License compliance
pip-licenses --format=json --with-license-file
```

**Policy:**
- Zero critical/high CVEs in dependencies
- All licenses compatible (MIT, Apache-2.0, BSD, PSF)
- No GPL/AGPL (viral licenses)
- Dependency count < 50 (minimize attack surface)

### Stage 3: Permission Manifest Validation
```json
{
  "required_permissions": [
    "files:read",
    "providers:pindrop:call",
    "models:darija:infer"
  ],
  "denied_permissions": [
    "network:egress",
    "files:write",
    "subprocess:execute",
    "secrets:read"
  ],
  "resource_limits": {
    "cpu_seconds": 30,
    "memory_mb": 512,
    "disk_mb": 100,
    "network_mb": 0
  }
}
```

### Stage 4: Sandbox Execution (gVisor)
```yaml
# Container spec
apiVersion: v1
kind: Pod
spec:
  runtimeClassName: gvisor
  containers:
  - name: skill-sandbox
    image: trustguard/skill-runner:latest
    env:
    - NAME: SKILL_CODE
      VALUE: "<base64 encoded skill>"
    - NAME: TEST_INPUT
      VALUE: '{"test": "data"}'
    resources:
      limits:
        cpu: "500m"
        memory: "512Mi"
    securityContext:
      allowPrivilegeEscalation: false
      readOnlyRootFilesystem: true
      runAsNonRoot: true
      capabilities:
        drop: ["ALL"]
    # NO network access by default
```

**Test Suite:**
1. **Health Check** — Skill loads, initializes, responds to ping
2. **Unit Tests** — Skill's own test cases (if provided)
3. **Integration Tests** — Mock tool calls, verify outputs
4. **Performance** — Latency < 5s, memory < 80% limit
5. **Adversarial** — Malformed inputs, oversized data, timeout
6. **Permission** — Attempt denied actions → verify blocked

### Stage 5: Human Review Gate
**Required for:** `risk_level >= medium` OR `network:egress` requested OR new `source_type`

**Reviewer:** Security Supervisor + HR Manager
**Checklist:**
- [ ] Security scan clean
- [ ] Dependencies clean
- [ ] Permissions minimal
- [ ] Sandbox tests pass
- [ ] Code review (sampling for large skills)
- [ ] License acceptable
- [ ] Maintenance commitment (if external)

---

## Skill Installation & Assignment

### Installation Flow
```
HR Manager initiates install
         │
         ▼
┌──────────────────┐
│ Create Container │──► gVisor isolated environment
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Inject Skill     │──► Code + dependencies + permission manifest
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Run Health Check │──► Must pass in < 10s
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│ Execute Tests    │──► Unit + Integration + Adversarial
└────────┬─────────┘
         │
         ▼
    ┌────┴────┐
    │         │
   Pass      Fail
    │         │
    ▼         ▼
Register   Rollback &
in Registry  Log Failure
    │
    ▼
Update Skill
status=approved
```

### Assignment Flow
```
Chief Agent requests skill for task
         │
         ▼
HR Manager checks:
  1. Existing agent + skill?
  2. Agent available?
  3. Skill approved?
         │
         ▼
    ┌────┴────┐
    │         │
   Yes        No
    │         │
    ▼         ▼
Assign     Discover/
to Agent   Install New
    │         │
    ▼         ▼
Learning   (See Discovery)
Test
    │
    ▼
Competency
Validated?
    │
    ▼
    ┌────┴────┐
    │         │
   Yes        No
    │         │
    ▼         ▼
Execute    Remediate/
Task       Retrain
```

---

## Employee Learning Workflow

### Learning Phases
| Phase | Duration | Activity | Validation |
|-------|----------|----------|------------|
| **Orientation** | 1 task | Read skill docs, examples, test cases | Quiz (auto-generated) |
| **Guided Practice** | 3 tasks | Execute with supervision (Chief Agent reviews each) | All 3 pass quality gate |
| **Independent** | 5 tasks | Execute solo, results logged | 4/5 pass quality gate |
| **Proficiency** | Ongoing | Regular tasks, proficiency tracked | Rolling 90% success rate |

### Competency Scoring
```python
proficiency_score = (
    0.3 * (guided_pass_rate) +
    0.4 * (independent_pass_rate) +
    0.2 * (quality_score_avg) +
    0.1 * (speed_percentile)
)
# Range: 0.00 - 1.00
# Threshold for "certified": >= 0.80
```

### Skill Proficiency Levels
| Level | Score | Meaning |
|-------|-------|---------|
| `novice` | 0.00 - 0.39 | Learning, needs supervision |
| `developing` | 0.40 - 0.59 | Can handle simple cases |
| `competent` | 0.60 - 0.79 | Reliable for standard tasks |
| `proficient` | 0.80 - 0.89 | Handles complex cases, mentors others |
| `expert` | 0.90 - 1.00 | Authority, defines best practices |

---

## Four Book-Based Marketing Skills (Internal)

These are **TrustGuard-internal skills** implemented from book frameworks, NOT external packages.

### Skill 1: `positioning-framework` — "Obviously Awesome"
```yaml
id: positioning-framework
name: "Obviously Awesome Positioning Framework"
source_type: internal
category: marketing
subcategory: positioning
version: 1.0.0
description: |
  Implements April Dunford's positioning methodology:
  1. Understand customer problems (not features)
  2. Identify true competitors (including "do nothing")
  3. Define unique value attributes
  4. Map attributes to customer segments
  5. Choose market frame of reference
  6. Create positioning statement
assigned_agents: [brand-strategy-agent, market-research-agent, cmo-agent]
test_cases:
  - input: "New deepfake detection feature"
    expected_output: "Positioning canvas with 5 components"
  - input: "Competitor launches cheaper API"
    expected_output: "Repositioning recommendation"
```

### Skill 2: `viral-content-framework` — "Contagious"
```yaml
id: viral-content-framework
name: "Contagious Viral Content Framework"
source_type: internal
category: marketing
subcategory: content
version: 1.0.0
description: |
  Implements Jonah Berger's STEPPS framework:
  - Social Currency: Make sharers look good
  - Triggers: Environmental reminders
  - Emotion: High-arousal feelings (awe, anger, anxiety)
  - Public: Observable behavior
  - Practical Value: Useful information
  - Stories: Narrative wrapper
assigned_agents: [content-strategy-agent, scriptwriter-agent, social-media-agent, creative-director-agent]
test_cases:
  - input: "Deepfake detection technical report"
    expected_output: "3 viral content angles with STEPPS scores"
  - input: "New Darija voice model release"
    expected_output: "Social media thread with triggers"
```

### Skill 3: `predictable-revenue-system` — "Predictable Revenue"
```yaml
id: predictable-revenue-system
name: "Predictable Revenue Outbound System"
source_type: internal
category: marketing
subcategory: sales
version: 1.0.0
description: |
  Implements Aaron Ross's predictable revenue methodology:
  1. Define Ideal Customer Profile (ICP)
  2. Build targeted account list
  3. Find right contacts (not generic info@)
  4. Personalized outreach sequences
  5. Specialized roles: SDR → AE → CS
  6. Metrics: SQLs, meetings, pipeline
assigned_agents: [sales-development-agent, market-research-agent, marketing-analytics-agent]
test_cases:
  - input: "Target: Fintech Series A in MENA"
    expected_output: "20-account list with contacts + outreach sequence"
  - input: "Current pipeline: 50 leads, 5 meetings"
    expected_output: "Funnel diagnosis + 3 improvement actions"
```

### Skill 4: `offer-design-framework` — "$100M Offers"
```yaml
id: offer-design-framework
name: "$100M Offers Grand Slam Framework"
source_type: internal
category: marketing
subcategory: product
version: 1.0.0
description: |
  Implements Alex Hormozi's offer design:
  1. Dream Outcome: What customer truly wants
  2. Perceived Likelihood: Proof it works
  3. Time Delay: How fast to value
  4. Effort & Sacrifice: Minimize friction
  5. Grand Slam: Outcome + Likelihood / (Time * Effort)
  6. Bonuses, Guarantees, Scarcity
assigned_agents: [product-advisor-agent, brand-strategy-agent, sales-development-agent, cmo-agent]
test_cases:
  - input: "Design partner program for TrustGuard"
    expected_output: "Offer document with 4 tiers, guarantees, urgency"
  - input: "Enterprise pricing for 1M checks/month"
    expected_output: "Pricing model with volume discounts, pilot offer"
```

---

## Skill Discovery Algorithm

### Trigger Conditions
1. Chief Agent encounters task → no agent has required skill
2. Agent recommends skill via `SKILL_RECOMMENDATION` message
3. HR Manager periodic scan (weekly) for capability gaps
4. User requests capability via Skill Academy UI

### Search & Rank
```python
def discover_skills(requirement: SkillRequirement) -> List[SkillCandidate]:
    candidates = []
    
    # Source 1: Anthropic Skills
    candidates += search_anthropic_skills(requirement)
    
    # Source 2: GitHub
    candidates += search_github_skills(requirement)
    
    # Source 3: Internal
    candidates += search_internal_skills(requirement)
    
    # Source 4: MCP Servers (as tool providers, not skills)
    mcp_tools = search_mcp_tools(requirement)
    
    # Rank by composite score
    for c in candidates:
        c.score = (
            0.30 * c.relevance_score +      # Semantic match to requirement
            0.20 * c.quality_score +        # Tests, docs, maintenance
            0.15 * c.security_score +       # Scan results
            0.15 * c.license_score +        # Compatibility
            0.10 * c.maintenance_score +    # Activity, responsiveness
            0.10 * c.cost_score             # Free vs paid, compute needs
        )
    
    return sorted(candidates, key=lambda c: c.score, reverse=True)[:10]
```

---

## Skill Academy UI Specification

### Views

#### 1. Marketplace (Browse)
- **Filters:** Category, subcategory, source, risk level, license, status
- **Search:** Semantic (embeddings) + keyword
- **Cards:** Name, description, version, source, risk badge, test status, assigned agents
- **Actions:** View details, install, compare

#### 2. Skill Detail
- **Tabs:** Overview, Code, Dependencies, Permissions, Security, Tests, History, Versions
- **Security Panel:** Bandit/semgrep/OSV results with expandable findings
- **Test Panel:** Sandbox test results, performance metrics, adversarial results
- **Install Button:** Requires approval for `risk_level >= medium`

#### 3. My Skills (Installed)
- **Table:** Skill, version, status, assigned agents, proficiency, last used, updates available
- **Actions:** Update, rollback, unassign, deprecate

#### 4. Agent Skills
- **Matrix:** Agents × Skills with proficiency badges
- **Drag-drop:** Assign skill to agent
- **Learning View:** Per agent, per skill progress

#### 5. Learning Dashboard
- **Per Agent:** Current skill, phase, tasks completed, quiz scores, proficiency trend
- **Per Skill:** Agents learning, average time to proficiency, common failure points
- **Recommendations:** "Agent X would benefit from Skill Y based on task history"

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/skills` | List with filters, search, pagination |
| POST | `/api/skills` | Register new skill (HR only) |
| GET | `/api/skills/{id}` | Full skill detail |
| PATCH | `/api/skills/{id}` | Update metadata (curator) |
| POST | `/api/skills/{id}/install` | Trigger installation |
| GET | `/api/skills/{id}/installations` | Installation history |
| POST | `/api/skills/{id}/assign` | Assign to agent |
| DELETE | `/api/skills/{id}/assign/{agent_id}` | Unassign from agent |
| POST | `/api/skills/{id}/test` | Re-run sandbox tests |
| GET | `/api/skills/discover` | Search external sources |
| POST | `/api/skills/discover/evaluate` | Evaluate candidate skill |
| GET | `/api/agents/{id}/skills` | Agent's skills with proficiency |
| GET | `/api/agents/{id}/learning` | Learning progress |
| POST | `/api/skills/{id}/versions` | Create new version |

---

## Implementation Priority (Phase 5)

| Week | Focus | Deliverable |
|------|-------|-------------|
| 1 | Skill Registry CRUD, database, API | Skills table, registry API |
| 2 | Security pipeline (static, deps, permissions) | Automated scan on register |
| 3 | Sandbox infrastructure (gVisor, test runner) | Isolated execution environment |
| 4 | Installation flow, assignment, learning workflow | End-to-end skill → agent |
| 5 | Skill Academy UI, 4 book skills implementation | Marketplace, detail, learning views |
| 6 | Integration testing, Chief Agent skill requests | Live skill discovery → assignment |

---

## Current Status

| Component | Status |
|-----------|--------|
| Skill Registry Schema | ✅ Designed |
| Security Pipeline | 📋 Designed |
| Sandbox Infrastructure | 📋 Designed |
| Installation Flow | 📋 Designed |
| Learning Workflow | 📋 Designed |
| 4 Book Skills Spec | ✅ Specified |
| Skill Academy UI | 📋 Designed |
| Implementation | 📋 Phase 5 (Weeks 4-5) |

---

## Integration Points

| System | Integration |
|--------|-------------|
| **Chief Agent** | Requests skills via `SKILL_RECOMMENDATION`; receives skill availability in agent selection |
| **HR Manager** | Owns discovery, evaluation, installation, assignment, learning |
| **Security Supervisor** | Approves medium+ risk skills; audits installations |
| **Finance Agent** | Tracks skill costs (compute, external licenses, dev time) |
| **Message Bus** | `SKILL_INSTALLED`, `SKILL_ASSIGNED`, `LEARNING_COMPLETE` events |
| **3D Town** | Skill Academy building; agents visually "learn" at terminals |
| **Dashboard** | Skill marketplace, agent skills matrix, learning analytics |