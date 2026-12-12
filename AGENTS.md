# TrustGuard AI — Available Agents

**Generated:** 2026-12-08  
**Total:** 17 agents (13 C-suite + 4 custom TrustGuard)

---

## C-Suite Advisors (from `c-level-agents`)

| Agent | Role | Focus |
|-------|------|-------|
| `cs-caio-advisor` | Chief AI Officer | Model build-vs-buy, EU AI Act risk classification, AI cost economics, AI team org |
| `cs-cco-advisor` | Chief Customer Officer | Retention decomposition (GRR/NRR), customer segmentation, CS team coverage & org |
| `cs-cdo-advisor` | Chief Data Officer | AI training data rights, data product strategy, B2B customer-data valuation, data team org |
| `cs-cfo-advisor` | Chief Financial Officer | **Unit economics, runway, fundraising, dilution, board-grade financial decisions** |
| `cs-chief-of-staff` | Chief of Staff | Boardroom orchestration, decision logging, stale decision surfacing |
| `cs-chro-advisor` | Chief Human Resources Officer | Hiring strategy, comp bands, leveling ladders, org design, retention |
| `cs-ciso-advisor` | Chief Information Security Officer | Threat modeling, compliance, incident response, security architecture |
| `cs-cmo-advisor` | Chief Marketing Officer | ICP definition, positioning, message house, channel mix, category creation |
| `cs-coo-advisor` | Chief Operating Officer | Operating cadence, OKRs, scorecards, DRI clarity, scaling playbooks |
| `cs-cpo-advisor` | Chief Product Officer | Product vision, portfolio strategy, PMF, North Star metrics, roadmap focus |
| `cs-cro-advisor` | Chief Revenue Officer | Revenue forecasting, sales motion, NRR, ramp time, pipeline coverage |
| `cs-general-counsel-advisor` | General Counsel | Contract review, IP strategy, term sheet decoding, regulatory mapping *(not legal advice)* |
| `cs-vpe-advisor` | VP Engineering | Delivery throughput (DORA 4), eng hiring funnel, team structure, production discipline |

---

## TrustGuard AI Executive Team (Custom)

| Agent | Role | Equity | Focus |
|-------|------|--------|-------|
| `founder-ceo` | Founder & CEO | 85% beneficial | **Final calls: product, fundraising, hiring, strategy** — 14yo technical founder, Morocco |
| `technical-cofounder` | Technical Co-founder (target) | 10-15% | **Owns detection engine** — provider integrations, model serving, ML hiring |
| `ml-engineer` | Founding ML Engineer (target #2) | 1-2% | **Provider adapters, eval harnesses, data pipelines, model optimization** |
| `devrel` | DevRel / Developer Advocate (target #3) | 0.5-1% | **SDKs, docs, content, community, developer funnel** |

---

## Usage Patterns

### Direct Invocation
```bash
@cs-cfo-advisor "Review our $500K SAFE tranched: $5M cap, 20% discount, MFN ($150K close 1 → $100K at LOIs → $250K at $50K MRR)"
@cs-vpe-advisor "FastAPI/Next.js monolith vs. split services for model serving?"
@founder-ceo "Prioritize voice or document detection provider first?"
@technical-cofounder "Design the provider adapter interface contract"
```

### Dev Team (4-lens review)
```
> run this by the team: "Design the detection provider adapter interface"
```
Runs: **PM** + **Architect** + **Developer** + **QA** in parallel

### Custom Team (team-builder)
```
> team builder
> select: founder-ceo + technical-cofounder + cs-cfo-advisor + cs-vpe-advisor
> task: "Plan pre-seed fundraising timeline and technical milestones"
```

### Boardroom (c-level-agents)
```
/c-level-agents:boardroom "SAFE at $5M cap vs equity at $1.5M pre?"
/c-level-agents:founder-mode "How to structure co-founder equity split?"
/cs-onboard  # 6-question founder interview
```

---

## Agent Locations

```
~/.claude/agents/executive/
├── cs-caio-advisor.md
├── cs-cco-advisor.md
├── cs-cdo-advisor.md
├── cs-cfo-advisor.md
├── cs-chief-of-staff.md
├── cs-chro-advisor.md
├── cs-ciso-advisor.md
├── cs-cmo-advisor.md
├── cs-coo-advisor.md
├── cs-cpo-advisor.md
├── cs-cro-advisor.md
├── cs-general-counsel-advisor.md
├── cs-vpe-advisor.md
├── devrel.md
├── founder-ceo.md
├── ml-engineer.md
└── technical-cofounder.md
```

---

## Quick Start

1. **Fundraising strategy** → `@cs-cfo-advisor` + `@cs-cro-advisor` + `@founder-ceo`
2. **Technical architecture** → `@cs-vpe-advisor` + `@technical-cofounder` + `@ml-engineer`
3. **Product decisions** → `@cs-cpo-advisor` + `@founder-ceo` + `dev-team`
4. **Legal/compliance** → `@cs-general-counsel-advisor` + `@cs-ciso-advisor`
5. **Hiring plan** → `@cs-chro-advisor` + `@founder-ceo` + `@technical-cofounder`
6. **Go-to-market** → `@cs-cmo-advisor` + `@cs-cro-advisor` + `@devrel`

All agents support: `Read, Write, Edit, Bash, Grep, Glob, WebSearch, WebFetch` (C-suite: no Edit)