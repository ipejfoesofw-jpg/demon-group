# TrustGuard AI — Security Policy

**Version:** 1.0  
**Last Updated:** 2026-12-09  
**Status:** Living document — enforced in all phases

---

## 1. Security Principles

### Core Tenets
1. **Zero Trust** — Never trust, always verify. Every request authenticated, authorized, encrypted.
2. **Least Privilege** — Minimum permissions for every agent, service, human.
3. **Defense in Depth** — Multiple layers: network, application, data, human.
4. **Audit Everything** — Immutable logs for all sensitive operations.
5. **Secure by Default** — Safe configurations out of the box; opt-in for risk.
6. **Transparency** — Clear disclosure of capabilities, limitations, data handling.

### Threat Model
| Asset | Threats | Mitigations |
|-------|---------|-------------|
| Customer media (video/audio/docs) | Theft, tampering, unauthorized access | Encryption at rest/in transit, presigned URLs, virus scan, access logs |
| Investigation results | Manipulation, leakage | Merkle evidence chain, attestation JWTs, role-based access |
| Agent code & skills | Supply chain, sandbox escape | gVisor, static analysis, dependency scanning, permission manifests |
| API keys & secrets | Exposure, rotation failure | Vault/1Password, automatic rotation, scoped keys |
| User credentials | Phishing, brute force, reuse | Argon2id, MFA, rate limits, device fingerprinting |
| Model outputs | Prompt injection, hallucination | Structured outputs, confidence thresholds, human review gates |

---

## 2. Authentication & Authorization

### 2.1 Human Authentication
- **Password:** Argon2id (memory=64MB, iterations=3, parallelism=4)
- **MFA:** TOTP (required for admin, optional for users)
- **Session:** JWT access (15 min) + refresh (7 days, rotating)
- **CSRF:** Double-submit cookie + SameSite=Strict
- **Device Trust:** Fingerprint on login; new device → email verification
- **Failed Attempts:** 5 → 15 min lockout; 20 → 24 hr lockout + alert

### 2.2 Service Authentication
- **API Keys:** Prefixed (`tg_live_`, `tg_test_`), scoped permissions, rotatable
- **mTLS:** Service-to-service (backend ↔ workers, backend ↔ database)
- **JWT:** Internal service tokens (RS256, 1 hr expiry, audience-scoped)

### 2.3 Authorization Model (RBAC + ABAC)

#### Roles
| Role | Description | Default Permissions |
|------|-------------|---------------------|
| `super_admin` | Platform owner | All permissions |
| `org_admin` | Organization owner | Org-scoped all |
| `manager` | Team lead | Department-scoped manage |
| `analyst` | Investigation analyst | Investigations read/write, agents view |
| `viewer` | Read-only access | All read, no write |

#### Permissions (Namespaced)
```
investigations:read, investigations:write, investigations:delete, investigations:upload
agents:view, agents:manage, agents:skills
skills:view, skills:install, skills:assign, skills:manage
approvals:request, approvals:decide
marketing:create, marketing:publish, marketing:analytics
finance:view, finance:manage, finance:budgets
settings:view, settings:manage
security:audit, security:configure
providers:call, providers:manage
```

#### ABAC Conditions (Examples)
- `investigations:write` ONLY IF `org_id == user.org_id`
- `skills:install` ONLY IF `risk_level == 'low' OR user.role IN ('super_admin', 'org_admin')`
- `approvals:decide` ONLY IF `approval.requester != user.id`

---

## 3. Data Protection

### 3.1 Encryption
| State | Method | Key Management |
|-------|--------|----------------|
| **At Rest (DB)** | AES-256 (PostgreSQL TDE) | Cloud KMS / HashiCorp Vault |
| **At Rest (Files)** | SSE-S3 (MinIO) + envelope encryption | Per-object DEK, KEK in Vault |
| **In Transit (External)** | TLS 1.3 | Let's Encrypt / Cloudflare |
| **In Transit (Internal)** | mTLS (SPIFFE/SPIRE) | Automatic rotation |
| **Field-Level (PII)** | pgcrypto (AES-256) | Column-specific keys in Vault |

### 3.2 File Upload Security
```
Upload Flow:
1. Client requests presigned URL (POST /api/upload/presign)
2. Backend validates: type, size, user quota, investigation context
3. Backend returns presigned PUT URL (MinIO, 15 min expiry)
4. Client uploads directly to MinIO
5. MinIO triggers virus scan (ClamAV) via webhook
6. Scan result → if clean: create evidence record; if infected: delete, alert
7. File type verified via magic bytes (python-magic)
8. Metadata extracted, stored in investigation evidence table
```

**Allowed Types:** Video (mp4, mov, webm), Audio (wav, mp3, m4a), Image (jpg, png, webp), Document (pdf)
**Max Size:** 500 MB per file, 2 GB per investigation
**Quarantine:** All uploads scanned before processing

### 3.3 Data Retention & Deletion
| Data Type | Retention | Deletion Method |
|-----------|-----------|-----------------|
| Investigation media | 90 days (configurable) | Secure shred (DoD 5220.22-M) |
| Investigation results | 7 years (compliance) | Soft delete → purge after legal hold |
| Agent logs | 1 year | Auto-purge |
| Audit logs | 7 years | Immutable (append-only table) |
| Skill sandbox data | 24 hours | Container destruction |
| User sessions | 30 days inactive | Token revocation |

### 3.4 PII Handling
- **Minimize:** Collect only what's necessary for investigation
- **Pseudonymize:** Internal IDs, not emails, in agent communications
- **Access Log:** Every PII read logged with user, purpose, timestamp
- **Right to Delete:** API endpoint for GDPR Art. 17 compliance

---

## 4. Agent & Skill Security

### 4.1 Agent Runtime Security
- **Isolation:** Each agent type runs in separate Celery queue/worker pool
- **Resource Limits:** CPU, memory, disk, time per task (configured per agent)
- **Network Egress:** Deny by default; explicit allowlist per agent skill
- **File System:** Read-only root; tmpfs for /tmp; no host mounts
- **Secrets:** Injected via environment at task start; never in code/config

### 4.2 Skill Sandbox (gVisor)
```yaml
# Every skill runs in isolated gVisor container
runtimeClassName: gvisor
spec:
  containers:
  - name: skill
    image: trustguard/skill-runner:{skill_id}
    securityContext:
      runAsNonRoot: true
      runAsUser: 65532
      readOnlyRootFilesystem: true
      allowPrivilegeEscalation: false
      capabilities:
        drop: ["ALL"]
      seccompProfile:
        type: RuntimeDefault
    resources:
      limits:
        cpu: "1000m"
        memory: "1Gi"
        ephemeral-storage: "500Mi"
    # Network policy: deny all egress except explicitly allowed
    env:
    - name: ALLOWED_DOMAINS
      value: "api.pindrop.com,api.realitydefender.com"
```

### 4.3 Skill Installation Pipeline
```
1. Discovery → 2. Static Analysis → 3. Dependency Scan → 4. Permission Review
     ↓              ↓                    ↓                   ↓
  Source Check   Bandit + Semgrep    OSV + GitHub       Manifest vs
  (license,      (custom rules)      Advisories         Principle of
   maintenance)                            (zero critical)  Least Privilege
                                                      ↓
                        5. Sandbox Test → 6. Human Gate → 7. Registry
                           (gVisor)        (risk>=med)    (approved)
```

### 4.4 Provider Integration Security
- **Adapter Pattern:** Each provider behind unified interface
- **Credential Storage:** Vault, never in code/env
- **Request Signing:** HMAC-SHA256 for providers requiring it
- **Response Validation:** Schema validation, size limits, timeout
- **Circuit Breaker:** Fail fast, fallback to next provider
- **Audit:** Every provider call logged with request/response hash

---

## 5. Network & Infrastructure Security

### 5.1 Network Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                      VPC (10.0.0.0/16)                      │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │ Public Subnet│  │ Private Subnet│  │  Data Subnet       │  │
│  │ (ALB, NAT)   │  │ (App, Workers)│  │  (PostgreSQL,      │  │
│  │              │  │               │  │   Redis, MinIO)    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
│         │                │                    │              │
│         ▼                ▼                    ▼              │
│  ┌─────────────────────────────────────────────────────┐   │
│  │              Security Groups + NACLs                │   │
│  │  ALB: 443 in, 80→443 redirect                       │   │
│  │  App: ALB only, 8000                                │   │
│  │  Workers: App only, no inbound                      │   │
│  │  DB: App + Workers only, 5432                       │   │
│  │  Redis: App + Workers only, 6379                    │   │
│  │  MinIO: App + Workers only, 9000                    │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### 5.2 Kubernetes Hardening (Production)
- **Pod Security Standards:** Restricted
- **Network Policies:** Default deny, explicit allow
- **Admission Control:** Kyverno (no privileged, no hostPath, etc.)
- **Runtime Security:** Falco (anomaly detection)
- **Image Security:** Cosign signatures, Trivy scan in CI, base image pinning
- **Secrets:** External Secrets Operator → Vault/1Password

### 5.3 Monitoring & Alerting
| Alert | Condition | Severity | Response |
|-------|-----------|----------|----------|
| Auth anomaly | >10 failed logins/5min/IP | High | Auto-block IP, notify |
| Privilege escalation | New admin role assigned | Critical | Immediate review |
| Data exfiltration | >100MB upload/unusual time | High | Block, investigate |
| Skill sandbox escape | gVisor violation | Critical | Quarantine, forensic |
| Provider error rate | >5% errors/5min | Medium | Circuit break, alert |
| Cost anomaly | >2x baseline daily spend | High | Alert finance, pause non-critical |

---

## 6. Application Security

### 6.1 Input Validation
- **All Inputs:** Pydantic schemas with strict validation
- **File Uploads:** Magic bytes + extension + size + virus scan
- **API Parameters:** Allowlist enums, regex for IDs, length limits
- **WebSocket Messages:** Schema validation, rate limiting per connection

### 6.2 Output Encoding
- **HTML:** Auto-escaped (Jinja2 autoescape)
- **JSON:** Proper content-type, no JSONP
- **PDF:** Generated server-side, no user-controlled LaTeX
- **Logs:** Structured JSON, no PII in logs

### 6.3 Security Headers
```python
# FastAPI middleware
app.add_middleware(
    SecurityHeadersMiddleware,
    hsts=True,
    csp="default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self'; connect-src 'self' wss:; frame-ancestors 'none';",
    referrer_policy="strict-origin-when-cross-origin",
    permissions_policy="geolocation=(), microphone=(), camera=()",
)
```

### 6.4 Dependency Management
- **Lockfiles:** Poetry (backend), pnpm (frontend) — committed
- **Scanning:** Dependabot + OSV daily, Trivy in CI
- **Policy:** No critical/high CVEs in production; 48hr SLA for patch
- **Supply Chain:** Sigstore verification for base images

---

## 7. Incident Response

### 7.1 Severity Levels
| Level | Definition | Response Time | Examples |
|-------|------------|---------------|----------|
| **SEV-1** | Active breach, data loss, service down | 15 min | DB exfiltration, ransomware, API key leak |
| **SEV-2** | Vulnerability exploited, partial impact | 1 hour | XSS in dashboard, skill sandbox escape |
| **SEV-3** | Vulnerability found, no exploitation | 24 hours | CVE in dependency, misconfiguration |
| **SEV-4** | Security improvement, no risk | Next sprint | Header missing, log enhancement |

### 7.2 Response Playbook (SEV-1/2)
1. **Detect** → Alert fires (PagerDuty/Telegram)
2. **Triage** → On-call confirms, assigns severity
3. **Contain** → Block IP, revoke tokens, isolate workload
4. **Investigate** → Logs, forensic capture, root cause
5. **Remediate** → Patch, rotate, restore, verify
6. **Communicate** → Stakeholder update (template per severity)
7. **Postmortem** → Blameless, action items, 5 whys
8. **Improve** → Detection rules, runbook updates

### 7.3 Forensic Readiness
- **Log Retention:** 7 years immutable (audit_logs table)
- **PCAP:** VPC flow logs enabled
- **Memory Dumps:** On crash/alert (sidecar)
- **Chain of Custody:** Evidence hashing, signed exports

---

## 8. Compliance & Privacy

### 8.1 Regulatory Mapping
| Regulation | Applicability | Controls |
|------------|---------------|----------|
| **GDPR** | EU customers/data | Art. 25 (privacy by design), Art. 32 (security), Art. 17 (deletion), DPA |
| **ePrivacy** | Cookies, tracking | Consent banner, no non-essential cookies |
| **Moroccan Law 09-08** | Local data protection | CNPD registration, local storage option |
| **SOC 2 Type II** | Enterprise targets | Audit trail, access control, encryption, monitoring |
| **ISO 27001** | Future certification | ISMS, risk assessment, continuous improvement |

### 8.2 Data Processing Agreement (DPA)
- Standard contractual clauses for international transfer
- Subprocessor list (providers, cloud, monitoring)
- Breach notification: 72 hours to controller
- Data processing instructions: Investigation-only purpose

### 8.3 Privacy by Design
- **Purpose Limitation:** Media used only for requested investigation
- **Data Minimization:** No extra fields collected
- **Storage Limitation:** Auto-delete per retention policy
- **Accuracy:** User can flag incorrect results
- **Integrity:** Merkle evidence chain, attestation
- **Confidentiality:** Encryption, access control, need-to-know

---

## 9. Secure Development Lifecycle

### 9.1 Code Review Requirements
- **All Changes:** PR required, 1 approval minimum
- **Security Review:** Required for auth, crypto, file upload, agent/skill code
- **Automated Checks:** Ruff, mypy, bandit, semgrep, Trivy in CI
- **Secrets Scan:** GitLeaks in CI + pre-commit

### 9.2 Testing Security
| Test Type | Tool | Frequency | Gate |
|-----------|------|-----------|------|
| SAST | Bandit, Semgrep | Every PR | Block on high |
| SCA | Trivy, OSV | Daily + PR | Block on critical |
| DAST | OWASP ZAP | Weekly staging | Report only |
| Pen Test | External | Quarterly | Remediate in 30d |
| Skill Sandbox | Custom | Every install | Block on fail |

### 9.3 Deployment Security
- **Staging:** Full production mirror, no real data
- **Production:** Blue-green, canary (10% → 50% → 100%)
- **Rollback:** <5 minutes, automated on error rate spike
- **Secrets:** Never in images, injected at runtime from Vault

---

## 10. Vendor & Provider Security

### 10.1 Provider Assessment
| Provider | Data Shared | Assessment | Contract |
|----------|-------------|------------|----------|
| Pindrop | Audio | SOC 2, penetration test | DPA, SLA, MFN |
| Reality Defender | Video, audio, image | SOC 2, ISO 27001 | DPA, SLA, MFN |
| Hive | Image, video, audio | SOC 2 | DPA, SLA |
| Sensity | Video, image | SOC 2 | DPA |
| Attestiv | Provenance | SOC 2 | DPA |
| ElevenLabs | Text (voiceover) | SOC 2 | DPA |
| Cloudflare | Traffic, WAF | SOC 2, ISO 27001 | DPA |

### 10.2 Provider Security Requirements
- [ ] SOC 2 Type II or ISO 27001
- [ ] DPA with SCCs
- [ ] Data residency options (EU/Morocco)
- [ ] No training on customer data
- [ ] Breach notification ≤ 24 hours
- [ ] Right to audit / penetration test
- [ ] Contractual MFN clause

---

## 11. Security Checklist (Per Phase)

### Phase 2 — Core Platform
- [ ] Auth implementation reviewed
- [ ] RBAC tested (all permutations)
- [ ] WebSocket auth + subscription filtering
- [ ] Database encryption verified
- [ ] File upload pipeline tested (virus, type, size)
- [ ] Audit logging on all mutations

### Phase 3 — AI Workforce
- [ ] Agent isolation verified
- [ ] Skill sandbox deployed (gVisor)
- [ ] Permission manifests enforced
- [ ] Provider adapters validated
- [ ] Cost tracking per agent/task

### Phase 4 — Investigations
- [ ] Evidence chain integrity (Merkle)
- [ ] Attestation JWT signing (RS256, HSM)
- [ ] Report generation no injection
- [ ] Secure deletion verified

### Phase 5 — Skills
- [ ] Security pipeline automated
- [ ] Sandbox escape attempts tested
- [ ] Dependency scanning integrated
- [ ] Human review gate enforced

### Phase 6 — Boardroom
- [ ] Session isolation (no cross-contamination)
- [ ] Opinion data encrypted
- [ ] Decision audit trail immutable

### Phase 7-8 — Marketing/Video
- [ ] Asset library access control
- [ ] Publishing tokens scoped, rotating
- [ ] No auto-publish enforcement
- [ ] Brand asset integrity (hash verification)

### Phase 9 — 3D Town
- [ ] WebGL sandbox (no host access)
- [ ] Asset loading CSP compliant
- [ ] Real-time data sanitized

### Phase 10-11 — Dashboard/Deploy
- [ ] Penetration test passed
- [ ] All security headers verified
- [ ] Monitoring alerts tuned
- [ ] Runbooks documented
- [ ] Disaster recovery tested

---

## 12. Contact & Reporting

### Security Issues
- **Email:** security@trustguard.ai
- **PGP:** Keybase / keys.openpgp.org (fingerprint in DNS TXT)
- **Bug Bounty:** YesWeHack (when program launches)
- **Response SLA:** 24hr acknowledgment, 72hr triage

### Internal Escalation
- **Security Supervisor Agent:** Auto-escalates SEV-1/2
- **Founder/CEO:** Notified on all SEV-1
- **Legal Counsel:** Engaged on data breach, regulatory

---

## 13. Version History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-12-09 | Founder/CEO | Initial comprehensive policy |

---

## 14. Enforcement

**This policy is mandatory.** Violations result in:
- **Code:** PR blocked, deploy blocked
- **Runtime:** Alert, quarantine, automatic rollback
- **Process:** Incident review, mandatory remediation
- **Personnel:** Retraining, access review, potential separation

**Exceptions:** Only via written approval from Security Supervisor + Founder/CEO, time-bounded, documented in risk register.

---

*End of Security Policy*