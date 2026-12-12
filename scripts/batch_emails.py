#!/usr/bin/env python3
"""
Generate 32 individualized .eml files from templates + contacts CSV
Run: python scripts/batch_emails.py
Output: emails/outbox/*.eml (open in mail client or copy/paste)
"""

import csv
import os
from pathlib import Path
from email.message import EmailMessage

OUTBOX = Path("emails/outbox")
OUTBOX.mkdir(parents=True, exist_ok=True)

# ============ CONTACTS (EDIT THESE) ============
COUNSEL_US = [
    {"firm": "Gunderson Dettmer", "partner": "[Partner Name]", "email": "[partner@gunderson.com]", "template": "counsel_us"},
    {"firm": "Orrick", "partner": "[Partner Name]", "email": "[partner@orrick.com]", "template": "counsel_us"},
    {"firm": "Cooley", "partner": "[Partner Name]", "email": "[partner@cooley.com]", "template": "counsel_us"},
]

COUNSEL_MA = [
    {"firm": "BMCE Law", "partner": "[Partner Name]", "email": "[partner@bmcelaw.ma]", "template": "counsel_ma"},
    {"firm": "DLA Piper Morocco", "partner": "[Partner Name]", "email": "[partner@dlapiper.com]", "template": "counsel_ma"},
]

DESIGN_PARTNERS = [
    {"company": "Yassir", "contact": "[CTO Name]", "email": "[cto@yassir.com]", "role": "CTO", "hook": "Super-app KYC at scale — CNIE/Passeport volume must be massive"},
    {"company": "Wave", "contact": "[Head of Fraud Name]", "email": "[fraud@wave.com]", "role": "Head of Fraud", "hook": "Mobile money onboarding in WAEMU — document fraud patterns are unique to the region"},
    {"company": "MNT-Halan", "contact": "[CTO Name]", "email": "[cto@mnt-halan.com]", "role": "CTO", "hook": "Fintech unicorn scaling KYC across Egypt — false positives directly cost you customers"},
    {"company": "FlexClub", "contact": "[VP Eng Name]", "email": "[vpeng@flexclub.com]", "role": "VP Engineering", "hook": "Car subscription identity verification — high-value, high-fraud vertical"},
    {"company": "Kuda", "contact": "[Head of Trust Name]", "email": "[trust@kuda.com]", "role": "Head of Trust", "hook": "Digital bank onboarding — Nigerian/UK regulators watch every false reject"},
    {"company": "Chipper Cash", "contact": "[CTO Name]", "email": "[cto@chippercash.com]", "role": "CTO", "hook": "Cross-border KYC — multiple document types, multiple jurisdictions, one stack"},
    {"company": "Paystack", "contact": "[Head of Fraud Name]", "email": "[fraud@paystack.com]", "role": "Head of Fraud", "hook": "Merchant KYC at scale — onboarding speed vs fraud tension every day"},
    {"company": "Flutterwave", "contact": "[VP Eng Name]", "email": "[vpeng@flutterwave.com]", "role": "VP Engineering", "hook": "Pan-African payments — document diversity is your moat and your pain"},
    {"company": "Lydia", "contact": "[CTO Name]", "email": "[cto@lydia-app.com]", "role": "CTO", "hook": "Neobank KYC — French regulator (ACPR) expects evidence, not black-box scores"},
    {"company": "Qonto", "contact": "[Head of Fraud Name]", "email": "[fraud@qonto.com]", "role": "Head of Fraud", "hook": "Business banking — beneficial owner verification adds document complexity"},
    {"company": "Swan", "contact": "[CTO Name]", "email": "[cto@swan.io]", "role": "CTO", "hook": "BaaS — your partners need consistent KYC, you need one API for all of them"},
    {"company": "Treezor", "contact": "[Head of Compliance Name]", "email": "[compliance@treezor.com]", "role": "Head of Compliance", "hook": "Regulated KYC — audit trails are non-negotiable for your license"},
    {"company": "Mangopay", "contact": "[VP Eng Name]", "email": "[vpeng@mangopay.com]", "role": "VP Engineering", "hook": "Marketplace payments — seller onboarding across 30+ document types"},
    {"company": "Checkout.com", "contact": "[Head of Fraud Name]", "email": "[fraud@checkout.com]", "role": "Head of Fraud", "hook": "Global payments — regional attack vectors like MENA voice clones invisible to global detectors"},
    {"company": "Tabby", "contact": "[CTO Name]", "email": "[cto@tabby.ai]", "role": "CTO", "hook": "BNPL — instant decisions mean false rejects = lost GMV immediately"},
    {"company": "Tamara", "contact": "[Head of Trust Name]", "email": "[trust@tamara.co]", "role": "Head of Trust", "hook": "BNPL KSA/UAE — Arabic document support is critical for your market"},
    {"company": "Geidea", "contact": "[VP Eng Name]", "email": "[vpeng@geidea.com]", "role": "VP Engineering", "hook": "Merchant acquiring — onboarding speed and document fraud in Saudi market"},
    {"company": "Fawry", "contact": "[CTO Name]", "email": "[cto@fawry.com]", "role": "CTO", "hook": "Bill pay + payments — Egyptian national ID and passport landscape unique"},
    {"company": "ValU", "contact": "[Head of Fraud Name]", "email": "[fraud@valu.com]", "role": "Head of Fraud", "hook": "Consumer finance — instant credit decisions need instant verification you trust"},
    {"company": "Paymob", "contact": "[VP Eng Name]", "email": "[vpeng@paymob.com]", "role": "VP Engineering", "hook": "Payment gateway — merchant KYC volume across Egypt, UAE, KSA, multiple countries"},
]

PROVIDERS = [
    {"name": "Pindrop", "contact": "[BD Name]", "email": "[bd@pindrop.com]", "why": "Best-in-class voice liveness and real-time audio analysis — essential for our call center KYC path (<200ms target)"},
    {"name": "Reality Defender", "contact": "[BD Name]", "email": "[bd@realitydefender.com]", "why": "Benchmark-leading multi-modal coverage — the quality bar for our consensus engine"},
    {"name": "Hive", "contact": "[BD Name]", "email": "[bd@thehive.ai]", "why": "Developer-friendly API, transparent volume pricing — the integration standard we want"},
    {"name": "Sensity", "contact": "[BD Name]", "email": "[bd@sensity.ai]", "why": "Specialized video deepfake and face-swap detection — closes our video modality gap"},
    {"name": "Attestiv", "contact": "[BD Name]", "email": "[bd@attestiv.com]", "why": "C2PA manifest consumer + document provenance — core to our evidence-first architecture"},
    {"name": "Deepware", "contact": "[BD Name]", "email": "[bd@deepware.ai]", "why": "Open-weight fallback option — strategic hedge for self-hosted/air-gapped deployments"},
    {"name": "Truepic", "contact": "[BD Name]", "email": "[bd@truepic.com]", "why": "Capture SDK + provenance — completes the chain from capture to verification"},
]

# ============ TEMPLATES ============
TEMPLATES = {
    "counsel_us": {
        "subject": "TrustGuard AI — Morocco-based Pre-Seed, $500K Tranched SAFE, Delaware Flip",
        "body": """Hi {partner},

I'm the founder of TrustGuard AI — a synthetic media detection platform (consensus engine routing Pindrop, Reality Defender, Hive via one API). We're Morocco-based, raising a $500K tranched pre-seed ($150K close 1 → $100K at 3 LOIs → $250K at $50K MRR) on a YC Post-Money SAFE ($5M cap, 20% discount, MFN).

Need: Delaware C-Corp formation + Morocco SubCo (SARL) + full pre-seed package.

Scope:
1. Delaware TopCo: Certificate of Incorporation, Bylaws, Founder RSPA (85% beneficial), 83(b), Nominee Director Agreement (0% equity)
2. YC Post-Money SAFE + tranched addendum ($5M cap, 20% discount, MFN, pro-rata)
3. Option Plan (10%) + grant templates
4. Morocco SARL formation (SubCo)
5. IP Assignment: All founders + contractors → TopCo
6. Intercompany Services Agreement (TopCo → SubCo, cost-plus 5-10%)
7. Lightweight Transfer Pricing Study (update annually)
8. Cap Table (current + pro forma tranched)

Budget: $20K fixed fee for formation package (US side)
Timeline: Engagement this week → close-ready in 3 weeks
Available for 15-min call: [Calendly link] — any day this week, 9am-11pm UTC

Deck attached (15 slides). Happy to share cap table and SAFE terms on call.

Best,
[Your Name]
Founder & CEO, TrustGuard AI
trustguard.ai"""
    },
    "counsel_ma": {
        "subject": "TrustGuard AI — Morocco SARL Formation + IP Assignment to Delaware TopCo",
        "body": """Hi {partner},

We're a Morocco-founded AI startup (TrustGuard AI) executing a Delaware flip for our $500K pre-seed. We need Morocco counsel for the SubCo side.

Scope:
1. SARL formation (SubCo of Delaware C-Corp)
2. IP Assignment: All Morocco IP (code, models, data, brand) → Delaware TopCo
3. Intercompany Services Agreement (TopCo → SubCo, cost-plus 5-10%)
4. Lightweight Transfer Pricing Study (OECD-compliant, update annually)
5. Founder employment/consulting agreements (Morocco law)
6. Ongoing corporate secretary (annual filings, board minutes)

Budget: $8K fixed for formation + IP assignment package
Timeline: Parallel with US counsel — 3 weeks to close-ready
Available for call: [Calendly link] — this week

US counsel: Gunderson Dettmer (coordinating both sides)

Best,
[Your Name]
Founder & CEO, TrustGuard AI"""
    },
    "design_partner": {
        "subject": "Your detector stack — 3 vendors, 3 SLAs, 1 consensus?",
        "body": """Hi {contact},

I'm building TrustGuard AI — a consensus detection layer that routes document and biometric checks across Pindrop, Reality Defender, Hive, and others through one API.

The problem I keep hearing from fintech/IDV teams:
- 3+ detector contracts, 3 SLAs, 3 invoices
- Single-model false positives blocking legit users
- Black-box scores auditors won't accept
- No coverage for Maghrebi/African attack vectors (Darija voice clones, CNIE forgeries)

{hook}

We solve this with:
1. One API — routes to best provider per modality, fails over automatically
2. Consensus scoring — Bayesian fusion with calibrated confidence intervals
3. Evidence packets — provenance, heatmaps, explainable flags (PDF auditors accept)
4. Regional models — 18-month headstart on Darija, Hassaniya, CNIE/Passeport forgeries

We're opening 3 design partner slots (3 months, $0 cost, price lock on conversion).

Interested in a 15-min demo with your test cases?

Best,
[Your Name]
Founder & CEO, TrustGuard AI
trustguard.ai | [Calendly link]

P.S. Happy to share our provider benchmark (blended $0.06/check target) if useful."""
    },
    "provider": {
        "subject": "Partnership: TrustGuard AI — Consensus Detection Layer (Pindrop + Reality Defender + Hive)",
        "body": """Hi {contact},

I'm building TrustGuard AI — a consensus detection layer that routes document, biometric, and deepfake checks across multiple providers through a single API. We're preparing for pre-seed close ($500K tranched) and designing our provider stack.

What we need:
- Annual contracts with volume tiers (100K → 500K → 1M checks/yr)
- MFN clause, 99.9% SLA, <200ms p99 latency
- Data residency in Morocco/EU at no premium
- Model version pinning (90-day notice)
- 12-month term, auto-renew opt-out

Our profile:
- Morocco-based, Delaware C-Corp (flip in progress)
- Target: Fintech/IDV/Gig marketplaces in MENA/Africa
- Phase 1: CNIE, Passeport, Carte de Séjour, Permis de Conduire + Voice liveness
- Design partners: 3 LOIs targeting (Yassir, Wave, MNT-Halan tier)
- Blended cost target: $0.06/check by Month 3

Why {name}: {why}

Can we schedule a 15-min call this week? Deck attached.

Best,
[Your Name]
Founder & CEO, TrustGuard AI
trustguard.ai | [Calendly link]"""
    },
}

def write_eml(to_email, subject, body, filename):
    msg = EmailMessage()
    msg["To"] = to_email
    msg["From"] = "[Your Name] <[your-email]@trustguard.ai>"
    msg["Subject"] = subject
    msg.set_content(body)

    filepath = OUTBOX / filename
    with open(filepath, "w") as f:
        f.write(msg.as_string())
    return filepath

def main():
    print(f"Generating emails in {OUTBOX}/")
    count = 0

    # US Counsel
    for c in COUNSEL_US:
        t = TEMPLATES[c["template"]]
        body = t["body"].format(partner=c["partner"])
        fn = f"01_counsel_us_{c['firm'].lower().replace(' ', '_')}.eml"
        write_eml(c["email"], t["subject"], body, fn)
        count += 1

    # Morocco Counsel
    for c in COUNSEL_MA:
        t = TEMPLATES[c["template"]]
        body = t["body"].format(partner=c["partner"])
        fn = f"02_counsel_ma_{c['firm'].lower().replace(' ', '_').replace('.', '')}.eml"
        write_eml(c["email"], t["subject"], body, fn)
        count += 1

    # Design Partners
    for d in DESIGN_PARTNERS:
        t = TEMPLATES["design_partner"]
        body = t["body"].format(contact=d["contact"], hook=d["hook"])
        fn = f"03_design_partner_{d['company'].lower().replace(' ', '_')}.eml"
        write_eml(d["email"], t["subject"], body, fn)
        count += 1

    # Providers
    for p in PROVIDERS:
        t = TEMPLATES["provider"]
        body = t["body"].format(contact=p["contact"], name=p["name"], why=p["why"])
        fn = f"04_provider_{p['name'].lower().replace(' ', '_')}.eml"
        write_eml(p["email"], t["subject"], body, fn)
        count += 1

    print(f"✅ Generated {count} .eml files in {OUTBOX}/")
    print("📧 Open each .eml in your mail client → edit placeholders → send")
    print("📝 Then update tracker checkboxes in the 3 tracker files")

if __name__ == "__main__":
    main()