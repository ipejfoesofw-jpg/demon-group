# Financial Model Assumptions — TrustGuard AI

**Generated:** 2026-12-08  
**Stage:** Pre-seed (pre-revenue, pre-pilot)  
**Model horizon:** 18 months (runway) → Seed raise milestone  
**Source of truth:** This document. All other financial artifacts (deck, one-pager, investor memo) must agree with these numbers.

---

## 1. Revenue Model Assumptions

### Pricing Tiers (Monthly Recurring) — VALUE-BASED (Corrected)

| Tier | Monthly Platform Fee | Document Check | Voice Minute | Video Minute | Provenance Write | Target Customer |
|------|---------------------|----------------|--------------|--------------|------------------|-----------------|
| **Sandbox** | $0 | 100 free | 30 min | 10 min | 50 | Evaluation |
| **Growth** | $299 | $0.40 | $0.10 | $0.50 | $0.05 | Startups, dev teams |
| **Scale** | $999 | $0.25 | $0.07 | $0.35 | $0.03 | Fraud teams, trust & safety |
| **Enterprise** | Custom ($3K+/mo) | $0.08-0.15 | $0.05-0.10 | $0.20-0.35 | Included | Banks, gov, large platforms |

### Usage Pricing (per analysis, value-based not cost-plus)

| Modality | Provider Cost (est.) | Customer Price | Gross Margin |
|----------|---------------------|----------------|--------------|
| Voice | $0.08 | $0.10 | 20% |
| Video | $0.20 | $0.35 | 43% |
| Image | $0.04 | $0.10 | 60% |
| Document | $0.12 | $0.25 | 52% |
| **Blended** | **$0.085** | **$0.12** | **35-41%** |

**Assumption:** Provider costs based on public API pricing + volume discounts at scale. Actual contracts negotiated post-funding.
**Key insight:** Value-based pricing (consensus of 3+ providers) justifies 3-5× single-provider cost. Not cost-plus.

### Revenue Mix (Month 18 Target — Value Pricing)

| Tier | Customers | Avg Checks/Mo | MRR Contribution | % of MRR |
|------|-----------|---------------|------------------|----------|
| Sandbox | 200 | 50 | $0 | 0% |
| Growth | 30 | 5,000 | $22,500 | 15% |
| Scale | 10 | 50,000 | $60,000 | 40% |
| Enterprise | 3 | 500,000 | $67,500 | 45% |
| **Total** | **243** | **~2.1M** | **$150,000** | **100%** |

**ARR at Month 18:** ~$1.8M (enterprise-weighted)

---

## 2. Customer Acquisition Assumptions

### Funnel Metrics (Conservative, Pre-Product-Market-Fit)

| Stage | Conversion Rate | Source |
|-------|-----------------|--------|
| Visitor → Signup (Developer) | 3% | DevTool SaaS benchmarks (PostHog, Flagsmith) |
| Signup → Active API User | 40% | Developer tool activation rates |
| Active User → Paid Developer | 5% | Freemium SaaS benchmarks |
| Paid Developer → Professional | 15% | Expansion motion (team seats, volume) |
| Professional → Enterprise Pilot | 25% | Design partner → enterprise motion |
| Enterprise Pilot → Closed Won | 50% | Pilot-to-close for fraud/IDV tools |

### Customer Acquisition Cost (CAC)

| Channel | Blended CAC | Payback Period (months) |
|---------|-------------|-------------------------|
| Developer (content/SEO/community) | $200 | 1.5 (at $299/mo) |
| Professional (outbound + referrals) | $3,000 | 3.5 (at $1,499/mo) |
| Enterprise (founder-led + design partner referrals) | $15,000 | 4.5 (at $10K+/mo) |

**Assumption:** Founder-led sales for first 12 months. First sales hire at Seed.

### Churn & Expansion

| Metric | Assumption | Rationale |
|--------|------------|-----------|
| Monthly logo churn (Developer) | 5% | High for self-serve dev tools |
| Monthly logo churn (Professional) | 2% | Team commitment, workflow integration |
| Monthly logo churn (Enterprise) | 1% | Multi-year contracts, high switching cost |
| Net Revenue Retention (NRR) | 120% | Usage expansion + tier upgrades |
| Expansion revenue (Year 1) | 30% of new ARR | Seat expansion, volume overages, modality add-ons |

---

## 3. Headcount Plan (18 Months)

| Role | Start Month | Monthly Cost (Loaded) | Equity | Notes |
|------|-------------|----------------------|--------|-------|
| Founder/CEO | 0 | $3,500 | 85% | Stipend only, Morocco-based; beneficial owner |
| Legal Co-Founder (Mother) | 0 | $0 | 0% | Nominee director/incorporator; bare trustee; no economic interest |
| Technical Co-founder | 3 | $4,000 | 10-15% | ML/Backend, equity-heavy |
| Founding Engineer (Full-stack) | 6 | $6,000 | 1-2% | Contractor → employee |
| DevRel/Developer Advocate | 9 | $7,000 | 0.5-1% | Content, SDK, community |
| **Total Monthly Burn (Month 12)** | | **$20,500** | | |

**Assumptions:**
- Morocco-based team = 40-60% cost advantage vs. US/EU
- Contractor-first, convert to employee after Seed
- All compensation includes social charges, tools, equipment
- No sales hire pre-Seed (founder-led)
- **Legal Structure:** Founder (minor) = 100% beneficial owner. Mother = legal incorporator, nominee director, bare trustee holding shares in trust. 0% equity, 0% economic rights, voting follows founder direction. Auto-transfers at 18.

---

## 4. Operating Expenses (Monthly)

| Category | Month 1-3 | Month 4-6 | Month 7-12 | Month 13-18 | Notes |
|----------|-----------|-----------|------------|-------------|-------|
| **Detection Providers** | $3,000 | $5,000 | $8,000 | $12,000 | Volume commits, 3-5 providers |
| **Cloud Infrastructure** | $500 | $1,000 | $2,500 | $5,000 | AWS/GCP, GPU inference, MinIO, monitoring |
| **Legal/Compliance** | $2,000 | $1,000 | $1,500 | $2,000 | Incorporation, IP, SOC 2 prep, contracts |
| **Go-to-Market** | $1,000 | $2,000 | $3,000 | $5,000 | Conferences, content, SDK docs, travel |
| **Tools/SaaS** | $500 | $800 | $1,200 | $2,000 | GitHub, Linear, Notion, monitoring, email |
| **Travel/Networking** | $1,000 | $2,000 | $3,000 | $4,000 | Morocco-Europe-MENA trips, conferences |
| **Contingency (10%)** | $800 | $1,180 | $1,920 | $3,000 | Buffer for unknowns |
| **Total OpEx (excl. payroll)** | **$8,800** | **$12,980** | **$21,120** | **$33,000** | |

---

## 5. Capital Requirements

### Pre-Seed Round: $150K (Target)

| Use of Funds | Amount | % | Timing |
|--------------|--------|---|--------|
| Detection Provider Contracts | $45,000 | 30% | Months 1-3 |
| Engineering (Contractor/Co-founder) | $40,000 | 27% | Months 1-6 |
| Infrastructure | $12,000 | 8% | Months 1-18 |
| Legal/Incorporation | $10,000 | 7% | Months 1-3 |
| Go-to-Market | $15,000 | 10% | Months 1-12 |
| Operating Buffer (18 mo runway) | $28,000 | 19% | Months 1-18 |
| **Total** | **$150,000** | **100%** | |

### Runway Calculation

| Month | Cumulative Burn | Cash Remaining | Notes |
|-------|-----------------|----------------|-------|
| 0 | $0 | $150,000 | Funded |
| 3 | $35,400 | $114,600 | Providers + legal + infra |
| 6 | $78,900 | $71,100 | Co-founder + eng + GTM |
| 9 | $128,500 | $21,500 | First hires + scale infra |
| 12 | $184,500 | **-$34,500** | **Runway ends ~Month 11** |
| 18 | $312,000 | **-$162,000** | |

**Correction:** $150K gives ~11 months runway at this burn rate. Need either:
- **Option A:** Raise $250K pre-seed (18 months runway)
- **Option B:** Reduce burn to ~$8K/mo (contractor-only, no co-founder salary until Seed)
- **Option C:** Accelerate revenue to $10K MRR by Month 6 (extends runway)

**Recommendation:** Target $250K pre-seed OR commit to Option B (lean) with $150K. Model below assumes Option B.

---

## 6. Lean Scenario (Option B: $150K, Contractor-Only)

### Adjusted Headcount

| Role | Start Month | Monthly Cost | Equity |
|------|-------------|--------------|--------|
| Founder/CEO | 0 | $3,500 | 70% |
| Contractor (Backend/ML) | 2 | $5,000 | 0% (paid hourly) |
| Contractor (Frontend) | 4 | $3,000 | 0% |
| DevRel (Part-time/Contractor) | 8 | $2,000 | 0.5% |
| **Total Monthly (Month 9)** | | **$13,500** | |

### Adjusted Burn & Runway

| Month | Payroll | OpEx | Total Monthly | Cumulative | Cash Remaining |
|-------|---------|------|---------------|------------|----------------|
| 1-3 | $10,500 | $8,800 | $19,300 | $57,900 | $92,100 |
| 4-6 | $18,000 | $12,980 | $30,980 | $150,840 | **-$840** |
| 7-9 | $27,000 | $15,000* | $42,000 | $276,840 | **-$126,840** |

*OpEx reduced: slower provider scaling, less travel

**Result:** Still ~6 months runway. **$150K is insufficient for 18 months at any realistic burn.**

### Revised Recommendation

**Target Pre-Seed: $250K-300K** for 18-month runway with:
- Founder stipend
- 1 technical co-founder (equity + modest cash)
- 1-2 contractors
- Provider contracts
- 18-month infrastructure + legal buffer

**Or:** Raise $150K pre-seed with explicit 9-10 month runway, targeting Seed at Month 6-7 with $10K MRR + design partners.

---

## 7. Seed Round Projection (Month 9-12)

### Target Metrics for Seed

| Metric | Target | Minimum Viable |
|--------|--------|----------------|
| MRR | $10,000+ | $5,000 |
| Design Partners | 3-5 | 2 |
| Enterprise LOIs | 2-3 | 1 |
| Active Developers | 500+ | 200 |
| Technical Co-founder | Hired | In pipeline |

### Seed Round Terms (Projected)

| Instrument | Terms |
|------------|-------|
| **Target Raise** | $1.5M - $2.5M |
| **Pre-money** | $8M - $12M |
| **Structure** | SAFE (cap + discount) or priced equity |
| **Use of Funds** | Team (5-7), GTM scale, enterprise features, SOC 2, compliance |

### Ownership Projection

| Round | Pre-Money | Raise | Post-Money | Founder % (Beneficial) | Legal Co-Founder | Employee Pool |
|-------|-----------|-------|------------|------------------------|------------------|---------------|
| Pre-Seed | $5M | $0.25M | $5.25M | ~85% | 0% (nominee) | 10% |
| Seed | $10M | $2M | $12M | ~72% | 0% (nominee) | 15% |
| Series A | $40M | $8M | $48M | ~58% | 0% (nominee) | 20% |

**Notes:**
- Founder % = beneficial ownership (economic rights)
- Legal Co-Founder (mother) holds legal title as bare trustee: 0% equity, 0% economic rights, 0% voting independence
- At 18: legal title transfers to founder automatically; mother steps down as director
- Employee pool carved from founder's beneficial allocation

---

## 8. Sensitivity Analysis

### Bear Case (Slow GTM, High Churn)
- Developer conversion: 2% (vs 5%)
- Enterprise pilot close: 25% (vs 50%)
- Month 18 ARR: $400K
- Seed raise: Difficult, lower valuation

### Base Case (Model Above)
- Month 18 ARR: $1.16M
- Seed: $2M at $10M pre

### Bull Case (Strong Pull, Viral Dev Adoption)
- Developer conversion: 10%
- Enterprise pilot close: 75%
- Month 18 ARR: $2.5M+
- Seed: $3M+ at $15M+ pre

---

## 9. Key Risks & Mitigants

| Risk | Probability | Impact | Mitigant |
|------|-------------|--------|----------|
| Provider costs higher than modeled | Medium | High | Negotiate volume discounts early; build provider-agnostic layer to swap |
| Enterprise sales cycle > 6 months | High | High | Start design partners Month 3; founder-led; use referenceable pilots |
| Technical co-founder not found | Medium | High | Contractor bridge; EF/Antler/YC co-founder matching; equity-heavy offer |
| Regulatory changes (EU AI Act) | Low | Medium | Privacy-first architecture; evidence-first UX aligns with transparency reqs |
| Competitor launches multi-modal | Medium | High | Speed to market; provider relationships; evidence UX moat; Morocco wedge |

---

## 10. Assumptions Log (For Investor Review)

| # | Assumption | Source | Confidence | Validation Plan |
|---|------------|--------|------------|-----------------|
| 1 | 5,000 target enterprises globally | Market research (aggregated) | Medium | Bottom-up verification Month 1-3 |
| 2 | $160K avg enterprise ACV | Public comps (Sift, Socure, Jumio) | Medium | Design partner pricing discussions |
| 3 | 3-5 design partners by Month 6 | Founder network + cold outreach | Medium | Track in CRM, weekly review |
| 4 | Provider costs at 20% margin | Public API pricing pages | High | Contract negotiation Month 1-2 |
| 5 | Morocco cost advantage 40-60% | Local salary data, remote benchmarks | High | Verify with local hires |
| 6 | 18-month runway at $250K | This model | Medium | Monthly burn tracking |
| 7 | NRR 120% at scale | B2B fraud/IDV benchmarks | Low | Track cohort expansion from Month 6 |

---

## 11. Version Control

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-12-08 | Founder | Initial model based on pre-seed strategy |

**Next update:** After first design partner conversations (Month 2-3) — update pricing, CAC, conversion assumptions with real data.

---

**Cross-Reference Check:** This model must agree with:
- ✅ PITCH_DECK_CONTENT.md (Slide 12, 14, 15)
- ✅ FUNDRAISING_STRATEGY.md (Section 3, 4, 6)
- ✅ INVESTOR_DATABASE.csv (check size/stage fit)
- ⬜ ACCELERATOR_OPPORTUNITIES.md (grant amounts)
- ⬜ COFOUNDER_OPPORTUNITIES.md (equity allocation)