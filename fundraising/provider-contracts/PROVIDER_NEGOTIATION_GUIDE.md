# TrustGuard AI — Provider Contract Negotiation Guide

**What This Supersedes:** Ad-hoc provider notes in EXECUTION_PLAN.md Section 5; replaces with production-ready negotiation framework, term sheets, and tracking.

**Linked From:** EXECUTION_PLAN.md (Section 5: Negotiate Provider Contracts), PROGRESS.md (Product/Providers section)

**User's Verbatim Instruction:** "/goal - [ ] Fix pricing across all materials... and use 'master-video-prompt.md' to generate ai content so we get clients"

---

## PROVIDER PRIORITY MATRIX

| Provider | Modalities | Priority | Why | Target Annual Commit |
|----------|------------|----------|-----|---------------------|
| **Pindrop** | Voice (real-time, <500ms) | P0 | Call center KYC, voice liveness, best-in-class audio | $15K |
| **Reality Defender** | Voice, Video, Image, Text | P0 | Benchmark leader, multi-modal, strong API | $20K |
| **Hive** | Image, Video, Audio | P0 | Dev-friendly, volume pricing, good docs | $10K |
| **Sensity** | Video, Image, Audio | P1 | Strong video deepfake, face swap detection | $8K |
| **Attestiv** | Provenance/C2PA, Document | P1 | C2PA manifest consumer, document provenance | $5K |
| **Deepware** | Video, Image | P2 | Open-weight fallback, self-host option | $3K |
| **Truepic** | Provenance, Capture SDK | P2 | Camera SDK integration, rev-share model | Partnership |

**Total Target Annual Commit: ~$61K** (from Tranche 1: $150K — $45K allocated)

---

## NEGOTIATION TARGETS (Per CFO Financial Model)

| Term | Target | Walk-Away | Rationale |
|------|--------|-----------|-----------|
| **Blended cost** | $0.060/check (Month 3) | $0.075/check | Enables 35-41% gross margin at $0.12 blended price |
| **Annual discount** | 15-20% off on-demand | 10% | Volume commitment value |
| **Volume tiers** | 100K / 500K / 1M | 100K only | Predictable scaling |
| **Tier step-down** | 10-15% per tier | 5% | Meaningful volume incentive |
| **MFN clause** | Yes — strict | Yes | Prevents provider favoritism |
| **SLA uptime** | 99.9% | 99.5% | KYC can't afford downtime |
| **Latency p99** | <200ms (real-time path) | <500ms | Call center/KYC requirement |
| **SLA credits** | 10% monthly fee per 0.1% below | 5% | Teeth in the contract |
| **Data residency** | MA/EU at no premium | MA/EU at ≤10% premium | Compliance requirement |
| **Model pinning** | 90-day notice + approval | 60-day notice | Prevent silent degradation |
| **Contract length** | 12 months, auto-renew opt-out | 24 months | Flexibility for early stage |
| **Termination for convenience** | 30-day notice | 60-day notice | Exit option if consensus fails |
| **IP ownership** | TrustGuard owns derivatives | Provider owns all | We build consensus IP |
| **Audit rights** | Annual security audit | None | SOC2/ISO27001 verification |

---

## OUTREACH EMAIL TEMPLATE (Week 1 — All 7 Providers)

**Subject:** Partnership: TrustGuard AI — Consensus Detection Layer (Pindrop + Reality Defender + Hive)

Hi [Provider Contact],

I'm building TrustGuard AI — a consensus detection layer that routes document, biometric, and deepfake checks across multiple providers through a single API. We're preparing for pre-seed close ($500K tranched) and designing our provider stack.

**What we need:**
- Annual contracts with volume tiers (100K → 500K → 1M checks/yr)
- MFN clause, 99.9% SLA, <200ms p99 latency
- Data residency in Morocco/EU at no premium
- Model version pinning (90-day notice)
- 12-month term, auto-renew opt-out

**Our profile:**
- Morocco-based, Delaware C-Corp (flip in progress)
- Target: Fintech/IDV/Gig marketplaces in MENA/Africa
- Phase 1: CNIE, Passeport, Carte de Séjour, Permis de Conduire + Voice liveness
- Design partners: 3 LOIs targeting (Yassir, Wave, MNT-Halan tier)
- Blended cost target: $0.06/check by Month 3

**Why [Provider]:** [Specific reason per provider — see below]

Can we schedule a 15-min call this week? Deck attached.

Best,
[Your Name]
Founder & CEO, TrustGuard AI
trustguard.ai | [Calendly]

---

### PROVIDER-SPECIFIC "WHY" LINES

| Provider | Why Line |
|----------|----------|
| **Pindrop** | "Best-in-class voice liveness and real-time audio analysis — essential for our call center KYC path (<200ms target)" |
| **Reality Defender** | "Benchmark-leading multi-modal coverage — the quality bar for our consensus engine" |
| **Hive** | "Developer-friendly API, transparent volume pricing — the integration standard we want" |
| **Sensity** | "Specialized video deepfake and face-swap detection — closes our video modality gap" |
| **Attestiv** | "C2PA manifest consumer + document provenance — core to our evidence-first architecture" |
| **Deepware** | "Open-weight fallback option — strategic hedge for self-hosted/air-gapped deployments" |
| **Truepic** | "Capture SDK + provenance — completes the chain from capture to verification" |

---

## CALL AGENDA (30 MIN PER PROVIDER)

| Time | Segment | Notes |
|------|---------|-------|
| 0-3 | Intro & Context | TrustGuard mission, consensus architecture, design partner traction |
| 3-10 | Technical Deep-Dive | API specs, latency, modalities, error codes, failover behavior |
| 10-20 | Commercial Terms | Walk through term sheet (below), negotiate |
| 20-25 | Legal/Compliance | Data residency, DPA, SOC2, audit rights, MFN |
| 25-30 | Next Steps | Redline timeline, legal review, target signature date |

---

## TERM SHEET TEMPLATE (Per Provider — Attach to Follow-Up)

```
NON-BINDING TERM SHEET — PROVIDER SERVICES AGREEMENT

Between: TrustGuard AI Inc. ("TrustGuard") and [Provider] ("Provider")
Date: [DATE]
Expires: [DATE + 30 days]

1. SERVICES
Provider shall make available its [modality] detection API ("Services") per the technical specifications in Exhibit A.

2. VOLUME COMMITMENT & PRICING
   Annual Commitment: [X] checks/year
   On-Demand Rate: $[Y]/check
   Volume Tiers:
     - Tier 1 (0-100K): $[Y]/check
     - Tier 2 (100K-500K): $[Y*0.85]/check (15% discount)
     - Tier 3 (500K-1M): $[Y*0.75]/check (25% discount)
     - Tier 4 (1M+): $[Y*0.70]/check (30% discount)
   True-up: Quarterly, excess billed at next tier rate
   Minimum Annual Spend: $[X * Y * 0.8] (20% discount floor)

3. SERVICE LEVELS
   Uptime: 99.9% monthly (excluding scheduled maintenance <4hrs/mo)
   Latency p99: <200ms (real-time path), <500ms (async path)
   Error Rate: <0.1% (5xx), <1% (4xx client errors)
   Credits: 10% of monthly fee per 0.1% uptime below 99.9%
   Scheduled Maintenance: 72hr notice, max 4hrs/mo, off-peak UTC

4. DATA & RESIDENCY
   Data Processing Addendum: Execute Provider DPA (GDPR Art. 28)
   Residency: Primary processing in EU (Frankfurt/Paris) + Morocco option at no premium
   Data Retention: 30 days post-processing, then purged
   No Training: Provider shall not use TrustGuard data for model training
   Audit: Annual SOC2 Type II + penetration test sharing

5. MODEL GOVERNANCE
   Version Pinning: 90-day written notice before model version change
   Approval Right: TrustGuard may reject model changes affecting accuracy >2%
   Rollback: Provider must support previous version for 180 days post-change
   Changelog: Monthly model change summary (accuracy, latency, false pos/neg delta)

6. MFN (MOST FAVORED NATION)
   If Provider offers better pricing/terms to any similar-volume customer,
   TrustGuard receives same terms retroactively to effective date.

7. TERM & TERMINATION
   Initial Term: 12 months from Effective Date
   Auto-Renew: 12 months unless either party gives 60-day written notice
   Termination for Convenience: 30-day notice, pay for usage + 1 month fee
   Termination for Cause: 15-day cure period for material breach
   Effect of Termination: Wind-down period 60 days at contracted rates

8. INTELLECTUAL PROPERTY
   TrustGuard IP: Consensus logic, fusion weights, evidence schemas, client integrations
   Provider IP: Models, APIs, underlying technology
   Derivatives: Joint improvements negotiated in good faith
   No Reverse Engineering: Standard

9. LIABILITY
   Cap: 12 months fees (excluding MFN, IP, confidentiality)
   Exclusions: Consequential, lost profits
   Indemnification: Standard mutual (IP, data protection, negligence)

10. GENERAL
    Governing Law: Delaware (TrustGuard) / [Provider HQ] — arbitration ICC
    Confidentiality: 3 years post-termination
    Assignment: Neither party without consent (except affiliate/acquirer)
    Force Majeure: Standard

EXHIBIT A: Technical Specifications
- Modalities covered
- API endpoints, auth, rate limits
- Error codes (mapped to TrustGuard 7-state contract)
- Webhook specs
- Sandbox environment access

EXHIBIT B: Volume Forecast (TrustGuard)
Month 1-3: 10K checks/mo
Month 4-6: 50K checks/mo
Month 7-12: 150K checks/mo
Year 2: 500K checks/mo
```

---

## PROVIDER-SPECIFIC NEGOTIATION NOTES

### Pindrop (P0 — Voice/Real-Time)
- **Leverage:** They want enterprise logos; we're early but high-growth MENA
- **Ask:** Real-time streaming API (WebSocket), <100ms, volume pricing
- **Risk:** Expensive ($0.10-0.50/check) — negotiate commit for $0.08 blended
- **Fallback:** If >$0.10 blended, use only for high-value call center KYC (10% volume)

### Reality Defender (P0 — Multi-Modal Benchmark)
- **Leverage:** Reference customer for MENA/Africa; they need geographic coverage
- **Ask:** Best volume tiers, all modalities, evidence output (heatmaps, provenance)
- **Risk:** May not have Darija-specific models — negotiate co-development clause
- **Fallback:** Use for image/video/text; voice via Pindrop

### Hive (P0 — Dev-Friendly, Volume)
- **Leverage:** Easy integration = faster GTM; they want startup portfolio
- **Ask:** Startup program pricing, self-serve onboarding, transparent docs
- **Risk:** Less accurate on documents vs specialized — position as "volume layer"
- **Fallback:** Primary for image/video bulk; supplement with RD/Sensity

### Sensity (P1 — Video Specialist)
- **Leverage:** Video deepfake focus; we need face-swap/morph detection
- **Ask:** Video-specific pricing, face-swap detection, lip-sync detection
- **Risk:** Single-modality — negotiate as add-on not core
- **Fallback:** Deepware open-weight for video if pricing fails

### Attestiv (P1 — Provenance/C2PA)
- **Leverage:** C2PA is our Tier 1 differentiator; they need adoption
- **Ask:** Manifest consumer API, document provenance, hash registry
- **Risk:** Newer API — negotiate SLA ramp (99.5% → 99.9% in 6 months)
- **Fallback:** Build minimal C2PA verification in-house (open-source)

### Deepware (P2 — Open-Weight Fallback)
- **Leverage:** Self-host option = strategic hedge; they want cloud customers
- **Ask:** Cloud API + self-host license, open-weight model access
- **Risk:** Lower accuracy — position as "free tier / fallback only"
- **Fallback:** Use only for shadow mode / testing

### Truepic (P2 — Capture SDK)
- **Leverage:** Camera-to-verification chain; they need distribution
- **Ask:** Rev-share (not upfront), SDK integration, provenance capture
- **Risk:** Different business model — negotiate as strategic partnership
- **Fallback:** Defer to Phase 2 (post-revenue)

---

## TRACKING SHEET (Update After Each Call)

| Provider | Outreach Sent | Call Booked | Call Done | Term Sheet Sent | Redline Received | Legal Review | Signed | Annual Commit | Blended Rate | Notes |
|----------|---------------|-------------|-----------|-----------------|------------------|--------------|--------|---------------|--------------|-------|
| Pindrop | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $15K | | |
| Reality Defender | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $20K | | |
| Hive | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $10K | | |
| Sensity | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $8K | | |
| Attestiv | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $5K | | |
| Deepware | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | $3K | | |
| Truepic | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Partnership | | |

**Weekly Targets:**
- Week 1: 7 outreach emails sent
- Week 2: 5 calls booked (P0 + P1)
- Week 2-3: 5 calls done, term sheets sent
- Week 3: 3+ contracts signed → **$45K allocated from Tranche 1**

---

## LEGAL REVIEW CHECKLIST (Per Contract)

Before signing, confirm with counsel:
- [ ] DPA executed (GDPR Art. 28)
- [ ] Data residency addendum (Morocco/EU)
- [ ] MFN clause enforceable (not "best efforts")
- [ ] SLA credits calculable and payable
- [ ] Model pinning + rollback rights clear
- [ ] Termination for convenience (30-day)
- [ ] IP ownership: TrustGuard owns consensus derivatives
- [ ] No training on TrustGuard data
- [ ] Audit rights (SOC2, pen test)
- [ ] Liability cap reasonable (12 months fees)
- [ ] Governing law + arbitration acceptable
- [ ] Force majeure includes provider model degradation

---

## INTEGRATION READINESS (Post-Signature)

| Provider | Sandbox Access | API Docs | Webhook Test | Failover Test | Evidence Output | Go-Live Target |
|----------|----------------|----------|--------------|---------------|-----------------|----------------|
| Pindrop | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 5 |
| Reality Defender | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 5 |
| Hive | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 5 |
| Sensity | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 6 |
| Attestiv | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 6 |
| Deepware | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Week 7 |
| Truepic | ⬜ | ⬜ | ⬜ | ⬜ | ⬜ | Phase 2 |

---

## BUDGET ALLOCATION (From Tranche 1: $150K)

| Category | Allocation | Notes |
|----------|------------|-------|
| Legal (Delaware flip + contracts) | $25K | Gunderson/Orrick + Morocco counsel |
| **Provider Contracts (Year 1)** | **$45K** | **P0: $45K, P1: $13K, P2: $3K** |
| Infrastructure (GPU, hosting, CI/CD) | $15K | A100/Colab, Vercel, GitHub |
| Data Collection (annotators, tools) | $5K | Label Studio, student stipends |
| Marketing (video, content, ads) | $5K | ElevenLabs, Figma, ad spend |
| Founder Living Expenses (6 mo) | $30K | $5K/mo Morocco |
| Buffer / Contingency | $25K | 15% reserve |
| **Total** | **$150K** | **Tranche 1 Close** |

---

## SUCCESS CRITERIA (End of Month 1)

- [ ] 3+ P0/P1 contracts signed (Pindrop, Reality Defender, Hive minimum)
- [ ] Blended cost ≤$0.075/check (on track for $0.060 by Month 3)
- [ ] MFN clauses in all signed contracts
- [ ] Data residency (MA/EU) confirmed at no premium
- [ ] Sandbox environments accessible for all signed providers
- [ ] Integration sprint planned (Week 5-6)
- [ ] **$45K allocated, $105K remaining in Tranche 1**