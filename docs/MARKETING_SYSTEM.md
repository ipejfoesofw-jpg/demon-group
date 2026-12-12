# TrustGuard AI — Marketing System Specification

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Design complete — implementation in Phase 7-8

---

## Overview

The Marketing Department is a fully autonomous AI team (12 agents) that researches, plans, creates, reviews, and publishes content with proper human approval gates. It operates on four book-based internal skills and integrates with the video production pipeline.

### Marketing Workflow (17 Steps)

```
1. Market Research          → Market Research Agent
2. Competitor Research      → Market Research Agent
3. Audience Research        → Market Research Agent
4. Brand Positioning        → Brand Strategy Agent + Positioning Agent (Obviously Awesome)
5. Campaign Strategy        → Chief Marketing Agent
6. Content Planning         → Content Strategy Agent
7. Scriptwriting            → Scriptwriter Agent (Contagious)
8. Creative Direction       → Creative Director Agent (Contagious)
9. Video Production         → Video Production Agent
10. Motion Design           → Motion Design Agent
11. Voiceover               → Voiceover Agent (ElevenLabs)
12. Quality Review          → Quality Manager (cross-dept)
13. Caption Writing         → Social Media Agent
14. Scheduling              → Social Media Agent
15. Publishing              → Advertising Agent + Social Media Agent
16. Analytics               → Marketing Analytics Agent
17. Improvement             → All (retrospective)
```

**Each step = Task assigned to specific agent. No step skipped. Human approval at steps 12 & 15.**

---

## Department Structure (12 Agents)

| # | Agent ID | Role | Book Skill | Primary Output |
|---|----------|------|------------|----------------|
| 1 | `cmo-agent` | Chief Marketing Agent | All | Strategy, budget, coordination |
| 2 | `market-research-agent` | Market Research Agent | Predictable Revenue | Research reports, ICP, competitor matrix |
| 3 | `brand-strategy-agent` | Brand Strategy Agent | Obviously Awesome | Positioning canvas, messaging house |
| 4 | `positioning-agent` | Positioning Agent | Obviously Awesome | Positioning statements, battlecards |
| 5 | `content-strategy-agent` | Content Strategy Agent | Contagious | Content pillars, calendar, formats |
| 6 | `scriptwriter-agent` | Scriptwriter Agent | Contagious | Scripts, ad copy, email sequences |
| 7 | `creative-director-agent` | Creative Director Agent | Contagious | Visual direction, brand guidelines |
| 8 | `video-production-agent` | Video Production Agent | — | Production coordination, asset management |
| 9 | `motion-design-agent` | Motion Design Agent | — | Animation specs, transitions, timing |
| 10 | `voiceover-agent` | Voiceover Agent | — | ElevenLabs voice generation, direction |
| 11 | `social-media-agent` | Social Media Agent | Contagious | Platform optimization, scheduling, captions |
| 12 | `community-manager-agent` | Community Manager Agent | — | Engagement, feedback, UGC |
| 13 | `marketing-analytics-agent` | Marketing Analytics Agent | Predictable Revenue | Dashboards, attribution, funnel analysis |
| 14 | `advertising-agent` | Advertising Agent | $100M Offers | Ad creative, targeting, optimization |
| 15 | `sales-development-agent` | Sales Development Agent | Predictable Revenue | Outreach, qualification, handoff |

---

## Four Book-Based Internal Skills

### Skill 1: `positioning-framework` — "Obviously Awesome" (April Dunford)

**Purpose:** Transform technical features into customer-centric positioning that wins deals.

**Framework Steps (Implemented as Agent Tasks):**

| Step | Agent | Input | Output |
|------|-------|-------|--------|
| 1. Competitive Alternatives | Market Research | Product features | List of true alternatives (incl. "do nothing") |
| 2. Unique Attributes | Brand Strategy | Technical specs | Differentiated capabilities list |
| 3. Value Mapping | Brand Strategy | Attributes + Customer pain | Value themes (not features) |
| 4. Target Segmentation | Market Research | Value themes | Best-fit customer segments |
| 5. Market Category | CMO | Segments + Landscape | Frame of reference |
| 6. Positioning Statement | Positioning | All above | "For [segment], [product] is the [category] that [value]" |

**TrustGuard Application:**
- "For fintech compliance teams, TrustGuard is the consensus detection layer that eliminates single-detector blind spots — because no single model catches everything."
- Battlecards for: Pindrop, Reality Defender, Hive, Sensity, Attestiv, in-house build

**Assigned Agents:** `brand-strategy-agent`, `market-research-agent`, `cmo-agent`

**Test Cases:**
```yaml
- name: "New feature positioning"
  input: "Darija voice cloning detection model"
  expected: "Positioning canvas with 6 components + 3 battlecards"
  
- name: "Competitor response"
  input: "Competitor launches $0.01/check pricing"
  expected: "Repositioning memo: value > price, consensus > single"
```

---

### Skill 2: `viral-content-framework` — "Contagious" (Jonah Berger)

**Purpose:** Create content people *want* to share using STEPPS framework.

**STEPPS Implementation:**

| Principle | Agent Application | Content Output |
|-----------|-------------------|----------------|
| **Social Currency** | Scriptwriter | "Insider knowledge" angles — "What detectors don't tell you" |
| **Triggers** | Content Strategy | Environmental cues — "Every KYC approval = potential fraud" |
| **Emotion** | Scriptwriter | High-arousal: Awe (tech), Anger (fraud), Anxiety (risk) |
| **Public** | Social Media | Visible behavior — "Share your detection story" |
| **Practical Value** | Content Strategy | Actionable — "3 signs your vendor is missing deepfakes" |
| **Stories** | Creative Director | Narrative wrapper — "The day our KYC approved a fraudster" |

**TrustGuard Application:**
- Reel hooks: "Three detectors. Three verdicts. One face."
- LinkedIn threads: "We tested 500 deepfakes against 7 detectors. Here's what missed."
- Case studies: "How [Company] cut false positives 40% with consensus"

**Assigned Agents:** `content-strategy-agent`, `scriptwriter-agent`, `social-media-agent`, `creative-director-agent`

**Test Cases:**
```yaml
- name: "Technical report → viral thread"
  input: "Deepfake benchmark results (PDF)"
  expected: "10-tweet thread with STEPPS scores > 7/10 each"
  
- name: "Feature launch → shareable content"
  input: "New document fraud detection"
  expected: "3 content angles (Social Currency, Emotion, Practical Value)"
```

---

### Skill 3: `predictable-revenue-system` — "Predictable Revenue" (Aaron Ross)

**Purpose:** Build repeatable B2B outbound pipeline with specialized roles.

**System Components:**

| Component | Agent | Deliverable |
|-----------|-------|-------------|
| **ICP Definition** | Market Research | Firmographic + technographic + behavioral criteria |
| **Account List** | Sales Development | 200 target accounts, prioritized, enriched |
| **Contact Discovery** | Sales Development | Decision makers (not info@), verified emails |
| **Outreach Sequences** | Scriptwriter + Sales Dev | 5-touch sequences, personalized, value-first |
| **Role Specialization** | CMO | SDR (outbound) → AE (close) → CS (expand) |
| **Metrics Dashboard** | Marketing Analytics | SQLs, meetings, pipeline, conversion, CAC |

**TrustGuard Application:**
- ICP: Fintech/IDV/Gig, 50-500 emp, Series A-C, MENA/Africa focus
- Sequences: "3 detectors problem" → "Consensus demo" → "Design partner LOI"
- No purchased lists. No spam. Personalized from research.

**Assigned Agents:** `sales-development-agent`, `market-research-agent`, `marketing-analytics-agent`

**Test Cases:**
```yaml
- name: "New market entry"
  input: "Target: UAE fintechs Series B+"
  expected: "50 accounts, 3 contacts each, 5-touch sequence, 20% reply rate target"
  
- name: "Pipeline review"
  input: "Current: 200 leads, 15 meetings, 3 SQLs"
  expected: "Funnel diagnosis + 3 specific improvements with owners"
```

---

### Skill 4: `offer-design-framework` — "$100M Offers" (Alex Hormozi)

**Purpose:** Design irresistible offers that reduce friction and increase conversion.

**Grand Slam Formula:**
```
Value = (Dream Outcome × Perceived Likelihood) / (Time Delay × Effort & Sacrifice)
```

**Implementation:**

| Element | Agent | TrustGuard Application |
|---------|-------|------------------------|
| **Dream Outcome** | Product Advisor | "Zero fraud, zero false rejections, auditor-ready proof" |
| **Perceived Likelihood** | Brand Strategy | "Design partner data: 40% fewer false positives, 99.2% detection" |
| **Time Delay** | Sales Development | "Sandbox in 1 day, production shadow in 1 week" |
| **Effort & Sacrifice** | CMO | "One API, 30-min integration, no vendor management" |
| **Bonuses** | Advertising | "Free threat intel feed, quarterly benchmark report" |
| **Guarantee** | CMO | "If consensus misses documented attack → 3 months free" |
| **Scarcity** | Sales Development | "3 design partner slots per quarter" |

**TrustGuard Offers:**
1. **Design Partner** — Free 3 months, price lock, case study rights
2. **Growth Tier** — $299/mo + $0.40/check, 100K checks included
3. **Scale Tier** — $999/mo + $0.25/check, 500K checks, dedicated SL
4. **Enterprise** — Custom, volume discounts, on-prem option, SLA

**Assigned Agents:** `product-advisor-agent`, `brand-strategy-agent`, `sales-development-agent`, `cmo-agent`

**Test Cases:**
```yaml
- name: "Design partner offer"
  input: "Need 3 LOIs for $100K tranche"
  expected: "Offer doc with Grand Slam score > 80, 3 tiers, guarantee"
  
- name: "Enterprise renewal"
  input: "Customer at $50K/yr, up for renewal"
  expected: "Expansion offer: +2 modalities, -15% unit cost, 2-yr lock"
```

---

## Video Production Pipeline (Phase 8)

### Creative Direction (TrustGuard Adaptation of Moves Group Style)

| Element | Moves Group | TrustGuard Adaptation |
|---------|-------------|----------------------|
| **Background** | Pure black | Pure black + faint dot grid + vignette |
| **Characters** | Glowing white pictograms | Glowing white pictograms (TrustGuard branded) |
| **Lines** | Thin white, dashed ground | Thin white, comet pen line draws scenes |
| **Text** | Small uppercase tags, big bold words | Same, word-by-word sync |
| **Color** | Blue MG logo only | **Cyan TrustGuard logo only** (#00D4FF) |
| **Animation** | Continuous glide, spark bursts | Same + radial sparks, push-ins, 3D tilt |
| **Voice** | ElevenLabs Jessica | ElevenLabs Jessica, v4, 1.03-1.08x |
| **Sound** | UI sounds, -14 LUFS, no music | Same |

### Production Workflow (Per Reel)

```
1. Topic Selection          → CMO + Content Strategy
2. Research                 → Market Research
3. Audience Selection       → Content Strategy
4. Content Angle            → Content Strategy (Contagious)
5. Script Writing           → Scriptwriter (Contagious) → 70-90 words
6. Storyboard (6 panels)    → Creative Director → Excalidraw/Figma
7. Visual Direction         → Creative Director → Brand guidelines
8. Asset Generation         → Motion Design + Video Production → SVG pictograms
9. Animation                → Video Production → After Effects/Rive/Remotion
10. Voiceover               → Voiceover Agent → ElevenLabs API
11. Sound Design            → Video Production → Audacity (UI sounds)
12. Assembly & Export       → Video Production → 1080x1920, 60fps, H.264
13. Caption Generation      → Social Media Agent → SRT/VTT + hashtags
14. Human Approval          → Quality Manager + CMO
15. Publishing              → Advertising + Social Media → Platform APIs
16. Performance Tracking    → Marketing Analytics → Dashboard
```

### 5 Reels from REEL_SCRIPTS.md (Ready for Production)

| Reel | Pillar | Hook | CTA |
|------|--------|------|-----|
| 1 | Consensus | 3 detectors, 3 verdicts, 1 face | "I'll show you the consensus report" |
| 2 | Evidence | Risk 0.847 — what does it MEAN? | "I'll send you a sample evidence packet" |
| 3 | MENA Advantage | CEO speaking Darija — it's fake | "I'll run your test clips on our consensus engine" |
| 4 | Consensus | 3 vendor contracts, 3 SLAs, 3 invoices | "I'll show you the integration" |
| 5 | Evidence | 50 legit users rejected this month | "I'll share the benchmark" |

---

## Marketing Workspace UI

### 1. Campaign Manager
- Kanban: Brief → Strategy → Production → Review → Approved → Published
- Timeline view with dependencies
- Budget tracker per campaign
- Owner assignment (agent + human reviewer)

### 2. Content Calendar
- Monthly/weekly view
- Content items: type, platform, status, assignee, due date
- Drag-drop rescheduling
- Conflict detection (same audience, same day)

### 3. Script Editor
- Side-by-side: Script + Contagious analysis (STEPPS scores)
- Version history
- Collaborative editing (human + agent)
- Export to storyboard

### 4. Storyboard Editor
- 6-panel grid (per reel spec)
- Visual reference + text + timing
- Asset library integration
- Export to production spec

### 5. Video Production Workspace
- Asset library (approved only)
- Timeline editor (Remotion/After Effects project sync)
- Review queue with time-coded comments
- Approval gates with e-signature

### 6. Brand Asset Library
- Logos, colors, typography, pictograms
- Usage guidelines
- Version control
- CDN links for publishing

### 7. Approval Center
- Pending items grouped by type
- Reviewer assignment
- SLA tracking (24h target)
- Audit trail

### 8. Publishing Manager
- Platform connections (LinkedIn, X, Instagram, TikTok, YouTube)
- Scheduling queue
- Platform-specific optimization
- Cross-post tracking

### 9. Analytics Dashboard
- Funnel: Impressions → Engagement → Clicks → Leads → SQLs → Meetings → Pipeline
- Cohort analysis (by campaign, content type, platform)
- Attribution (first-touch, last-touch, multi-touch)
- Cost per metric (CPM, CPC, CPL, CAC)

---

## Content Types & Templates

### Video (Reels/TikTok/Shorts)
- **Format:** 9:16, 1080x1920, 60fps, <32s
- **Template:** Hook → Story → Turn → CTA → Lockup
- **Frequency:** 5/week (Mon-Fri), 1 repost (Sat)

### LinkedIn Posts
- **Types:** Thought leadership, case study, benchmark, team insight
- **Length:** 150-300 words
- **Frequency:** 3/week

### X/Twitter Threads
- **Structure:** Hook tweet → 8-12 value tweets → CTA tweet
- **Frequency:** 2/week

### Email Sequences
- **Outbound:** 5-touch, value-first, personalized
- **Nurture:** Weekly insight, monthly benchmark
- **Tools:** Outreachr (existing CRM)

### Case Studies
- **Format:** Problem → Solution → Results → Testimonial
- **Length:** 800-1500 words
- **Approval:** Customer logo permission required

---

## Approval Gates (Non-Negotiable)

| Gate | Stage | Reviewers | Criteria |
|------|-------|-----------|----------|
| **Strategy** | Campaign brief | CMO + Founder | Aligns with OKRs, budget approved |
| **Creative** | Script + Storyboard | Creative Director + CMO | On-brand, Contagious score >7, legal safe |
| **Production** | Final video | Quality Manager + CMO | Specs met, no errors, captions accurate |
| **Publish** | Scheduled post | CMO + Founder | Approved video, correct platform, timing |
| **Spend** | Ad budget > $100 | Finance + Founder | ROI projection, budget available |

**No auto-publish. Ever.**

---

## Metrics & KPIs

### Leading Indicators (Weekly)
| Metric | Target | Owner |
|--------|--------|-------|
| Content pieces produced | 10/week | Content Strategy |
| STEPPS avg score | >7/10 | Scriptwriter |
| Outreach sequences launched | 5/week | Sales Development |
| Design partner conversations | 3/week | Sales Development |

### Lagging Indicators (Monthly)
| Metric | Target | Owner |
|--------|--------|-------|
| Inbound demo requests | 20/mo | CMO |
| Design partner LOIs | 1/mo | Sales Development |
| Pipeline generated | $500K/mo | Marketing Analytics |
| CAC (blended) | <$5K | Finance + Marketing Analytics |
| LTV:CAC | >3:1 | Finance + Marketing Analytics |

### Brand Indicators (Quarterly)
| Metric | Target |
|--------|--------|
| Unaided awareness (MENA fintech) | >15% |
| Share of voice (deepfake detection) | >10% |
| Net Promoter Score (design partners) | >50 |

---

## Implementation Priority (Phases 7-8)

| Week | Phase | Focus | Deliverable |
|------|-------|-------|-------------|
| 1 | 7 | Marketing agents + 4 skills | 15 agents registered, skills testable |
| 2 | 7 | Campaign workflow engine | Brief → Publish pipeline working |
| 3 | 7 | Marketing Workspace UI | Campaign, Calendar, Script, Storyboard views |
| 4 | 8 | Video production pipeline | Asset gen → Animation → Voice → Export |
| 5 | 8 | Creative system + 5 reels | All 5 REEL_SCRIPTS.md produced |
| 6 | 8 | Publishing + Analytics | Platform APIs, dashboard live |

---

## Integration Points

| System | Integration |
|--------|-------------|
| **Chief Agent** | Receives marketing tasks, coordinates with CMO agent |
| **HR/Skill Academy** | Installs 4 book skills, manages marketing agent learning |
| **Finance** | Tracks marketing costs, CAC, ROI, budget alerts |
| **Message Bus** | `CAMPAIGN_CREATED`, `CONTENT_APPROVED`, `VIDEO_PUBLISHED` events |
| **3D Town** | Creative Studio building; marketing agents visible at workstations |
| **Dashboard** | Marketing Workspace tabs, analytics, approval center |
| **Video Production** | Remotion/After Effects project sync, asset pipeline |

---

## Current Status

| Component | Status |
|-----------|--------|
| 15 Agent Specs | ✅ Complete |
| 4 Book Skills Spec | ✅ Complete |
| Video Pipeline Design | ✅ Complete |
| 5 Reel Scripts | ✅ Complete (`REEL_SCRIPTS.md`) |
| Creative Direction | ✅ Complete (TrustGuard brand) |
| Workspace UI Spec | ✅ Complete |
| Implementation | 📋 Phases 7-8 (Weeks 6-8) |

---

## Critical Rules

1. **No invented customers** — Every case study requires signed permission
2. **No fake metrics** — "Design partner data" only from real partners
3. **No guaranteed detection** — "Consensus reduces risk" not "catches all deepfakes"
4. **Human approval required** — Strategy, Creative, Production, Publish, Spend
5. **Brand consistency** — Cyan accent only, pictogram style, Moves Group adaptation
6. **Attribution always** — Source every claim, benchmark, statistic
7. **Compliance first** — No cold email to non-opt-in, GDPR/ePrivacy compliant