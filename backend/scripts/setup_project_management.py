#!/usr/bin/env python3
"""
Phase 6: Project Management - Task Assignment, Roadmaps, Sprints, Milestones

This script sets up:
1. Project tasks with proper assignment and dependencies
2. Sprint planning and roadmap creation
3. Milestone tracking with success criteria
4. Budget tracking per project
5. Task verification integration
"""

import asyncio
from datetime import datetime, timezone, timedelta
from uuid import UUID, uuid4
from decimal import Decimal

from sqlalchemy import select, and_

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    Project,
    ProjectTask,
    ProjectMilestone,
    ProjectBudget,
    ProjectEmployee,
    CompanyDepartment,
    Employee,
    ProjectStatus,
    ProjectType,
    VerificationStatus,
    VerificationRiskLevel,
    EmploymentType,
)
from app.services.project_service import ProjectService
from app.services.hr_service import HRService
from app.services.verification_service import VerificationService


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found")
    return company


async def get_projects(project_service: ProjectService, company_id: UUID) -> list[Project]:
    """Get all projects."""
    return await project_service.list_projects(company_id)


async def get_employees_by_department(hr_service: HRService, company_id: UUID, dept_slug: str) -> list[Employee]:
    """Get employees in a department."""
    depts = await hr_service.get_department_tree(company_id)
    dept = next((d for d in depts if d.slug == dept_slug), None)
    if not dept:
        return []
    return await hr_service.list_employees(company_id, department_id=dept.id, limit=50)


async def create_trustguard_ai_tasks(project_service: ProjectService, project: Project, employees: dict) -> int:
    """Create detailed tasks for TrustGuard AI project."""
    created = 0

    # Get key employees
    cto = employees.get("cto")
    vpe = employees.get("vpe")  # VP Engineering if exists
    ml_lead = next((e for e in employees.get("tech_team", []) if "ML" in e.job_title), None)
    backend_lead = next((e for e in employees.get("tech_team", []) if "Backend" in e.job_title), None)
    devrel = employees.get("devrel")
    cvo = employees.get("cvo")
    verification_team = employees.get("verification_team", [])

    tasks = [
        # Phase 1: Core Detection Engine
        {
            "title": "Design Detection Model Architecture",
            "description": "Design ensemble detection architecture combining multiple models and provider APIs",
            "objective": "Create technical specification for detection engine supporting image, video, audio, and document modalities",
            "acceptance_criteria": [
                "Architecture document with component diagrams",
                "Model selection rationale for each modality",
                "Provider integration strategy documented",
                "Scalability requirements defined (10M req/day)",
                "Latency targets: p99 < 100ms",
            ],
            "task_type": "design",
            "priority": "critical",
            "estimated_hours": 40,
            "assigned_to_id": ml_lead.id if ml_lead else cto.id if cto else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["ml_engineering", "synthetic_media_detection", "provider_integration"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "Implement Provider Adapter Framework",
            "description": "Build unified adapter pattern for third-party detection providers (Sensity, Reality Defender, Deepware, etc.)",
            "objective": "Create extensible provider integration framework with normalization, rate limiting, and circuit breakers",
            "acceptance_criteria": [
                "Base ProviderAdapter abstract class",
                "Sensity adapter implementation",
                "Reality Defender adapter implementation",
                "Rate limiting with token bucket",
                "Circuit breaker pattern",
                "Response normalization to unified schema",
                "Unit tests for all adapters",
            ],
            "task_type": "development",
            "priority": "critical",
            "estimated_hours": 80,
            "assigned_to_id": backend_lead.id if backend_lead else cto.id if cto else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["provider_integration", "backend_engineering"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "Build Model Serving Infrastructure",
            "description": "Deploy detection models with Triton Inference Server, GPU optimization, and autoscaling",
            "objective": "Production-ready model serving with <100ms p99 latency and 99.99% uptime",
            "acceptance_criteria": [
                "Triton Inference Server deployment",
                "Model repository with versioning",
                "GPU optimization (TensorRT, ONNX)",
                "Autoscaling based on request queue",
                "Health checks and readiness probes",
                "Load test: 10K req/s sustained",
                "Canary deployment pipeline",
            ],
            "task_type": "infrastructure",
            "priority": "high",
            "estimated_hours": 60,
            "assigned_to_id": backend_lead.id if backend_lead else cto.id if cto else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["mlops", "kubernetes", "infrastructure"],
            "verification_risk_level": VerificationRiskLevel.MEDIUM,
            "requires_second_verifier": False,
        },
        {
            "title": "Develop Evaluation Harness & Benchmarks",
            "description": "Create comprehensive evaluation framework for detection models across modalities",
            "objective": "Automated evaluation pipeline with FaceForensics++, DFDC, custom benchmarks",
            "acceptance_criteria": [
                "Evaluation dataset management",
                "Metrics: AUC, FPR, FNR, latency, throughput",
                "Regression detection on model updates",
                "A/B testing framework",
                "Dashboard for model comparison",
                "Automated nightly evaluation runs",
            ],
            "task_type": "development",
            "priority": "high",
            "estimated_hours": 50,
            "assigned_to_id": ml_lead.id if ml_lead else cto.id if cto else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["ml_engineering", "synthetic_media_detection", "testing"],
            "verification_risk_level": VerificationRiskLevel.MEDIUM,
            "requires_second_verifier": False,
        },
        # Phase 2: C2PA & Evidence Chain
        {
            "title": "Implement C2PA Verification Pipeline",
            "description": "Build C2PA manifest verification with trust anchor management and signature validation",
            "objective": "Verify content provenance with C2PA standards, supporting multiple trust anchors",
            "acceptance_criteria": [
                "C2PA manifest parser and validator",
                "Trust anchor store with CA management",
                "Signature chain verification",
                "Tamper detection with hash validation",
                "Integration with detection pipeline",
                "Test vectors from C2PA compliance suite",
            ],
            "task_type": "development",
            "priority": "critical",
            "estimated_hours": 60,
            "assigned_to_id": cvo.id if cvo else (verification_team[0].id if verification_team else cto.id if cto else None),
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["c2pa_verification", "cryptography", "backend_engineering"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        {
            "title": "Build Evidence Chain with Merkle Trees",
            "description": "Create immutable evidence chains for detection results with blockchain anchoring",
            "objective": "Court-admissible evidence chains with Merkle proofs and OpenTimestamps",
            "acceptance_criteria": [
                "Merkle tree construction from detection results",
                "OpenTimestamps integration for anchoring",
                "Evidence chain verification API",
                "Attestation report generation (PDF)",
                "Chain integrity verification",
                "Legal admissibility documentation",
            ],
            "task_type": "development",
            "priority": "critical",
            "estimated_hours": 50,
            "assigned_to_id": cvo.id if cvo else (verification_team[1].id if len(verification_team) > 1 else cto.id if cto else None),
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["evidence_chain", "cryptography", "merkle_trees"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        # Phase 3: API Platform
        {
            "title": "Build REST API with FastAPI",
            "description": "Create public API for detection, verification, and evidence retrieval",
            "objective": "Production API with authentication, rate limiting, OpenAPI docs, and SDKs",
            "acceptance_criteria": [
                "FastAPI application with async endpoints",
                "JWT authentication with scopes",
                "Rate limiting per tier",
                "OpenAPI/Swagger documentation",
                "Request/response validation with Pydantic",
                "Error handling with structured responses",
                "API versioning strategy",
            ],
            "task_type": "development",
            "priority": "high",
            "estimated_hours": 80,
            "assigned_to_id": backend_lead.id if backend_lead else cto.id if cto else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["backend_engineering", "api_design", "fastapi"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "Develop Multi-language SDKs",
            "description": "Create Python, TypeScript, and Go SDKs for API consumption",
            "objective": "Developer-friendly SDKs with full type safety and documentation",
            "acceptance_criteria": [
                "Python SDK with async support",
                "TypeScript SDK for Node/Browser",
                "Go SDK for backend services",
                "Auto-generated from OpenAPI spec",
                "Published to package registries",
                "Usage examples and tutorials",
            ],
            "task_type": "development",
            "priority": "medium",
            "estimated_hours": 60,
            "assigned_to_id": devrel.id if devrel else backend_lead.id if backend_lead else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["developer_relations", "sdk_design", "api_design"],
            "verification_risk_level": VerificationRiskLevel.LOW,
            "requires_second_verifier": False,
        },
        # Phase 4: AI Safety & Red Teaming
        {
            "title": "Implement Constitutional AI Training",
            "description": "Train detection models with constitutional AI principles for safety alignment",
            "objective": "Models that are helpful, harmless, and honest with provable safety properties",
            "acceptance_criteria": [
                "Constitutional principles defined",
                "RLHF training pipeline",
                "Safety evaluation benchmarks",
                "Red team assessment report",
                "Interpretability analysis",
                "Deployment with safety monitoring",
            ],
            "task_type": "research",
            "priority": "high",
            "estimated_hours": 100,
            "assigned_to_id": next((e for e in employees.get("ai_safety_team", []) if "Safety" in e.job_title), cto.id if cto else None),
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["ai_safety", "ml_engineering", "constitutional_ai"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        {
            "title": "Conduct Red Team Assessment",
            "description": "Full adversarial assessment of detection pipeline by internal red team",
            "objective": "Identify and remediate evasion, poisoning, and extraction vulnerabilities",
            "acceptance_criteria": [
                "Evasion attack attempts documented",
                "Model extraction resistance tested",
                "Poisoning/backdoor detection",
                "Prompt injection testing (if LLM components)",
                "Remediation for all critical findings",
                "Retest after fixes",
            ],
            "task_type": "security",
            "priority": "critical",
            "estimated_hours": 80,
            "assigned_to_id": employees.get("cso").id if employees.get("cso") else None,
            "assigned_by_id": cto.id if cto else None,
            "required_skills": ["red_teaming", "adversarial_ml", "vulnerability_research"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
    ]

    for task_data in tasks:
        if not task_data.get("assigned_to_id"):
            print(f"  Skipping '{task_data['title']}' - no assignee")
            continue

        try:
            task = await project_service.create_task(
                project_id=project.id,
                **task_data
            )
            created += 1
            print(f"  Created: {task.title} (assignee: {task_data['assigned_to_id']})")
        except Exception as e:
            print(f"  Error creating '{task_data['title']}': {e}")

    return created


async def create_bug_bounty_tasks(project_service: ProjectService, project: Project, employees: dict) -> int:
    """Create detailed tasks for AI Bug Bounty project (TENCENT-001)."""
    created = 0

    cso = employees.get("cso")
    special_ops = employees.get("special_ops", [])
    verification_team = employees.get("verification_team", [])

    # Map researchers by specialty
    researchers = {}
    for r in special_ops:
        if "Payment" in r.job_title:
            researchers["payment"] = r
        elif "API" in r.job_title:
            researchers["api"] = r
        elif "Mobile" in r.job_title:
            researchers["mobile"] = r
        elif "Cloud" in r.job_title:
            researchers["cloud"] = r
        elif "AI/ML" in r.job_title:
            researchers["ai"] = r
        elif "Web" in r.job_title:
            researchers["web"] = r
        elif "Network" in r.job_title:
            researchers["network"] = r
        elif "Supply" in r.job_title:
            researchers["supply"] = r
        elif "Cryptography" in r.job_title:
            researchers["crypto"] = r
        elif "Verification" in r.job_title:
            researchers["verification"] = r

    tasks = [
        # Reconnaissance Phase
        {
            "title": "TENCENT-001: Target Reconnaissance & Asset Mapping",
            "description": "Comprehensive reconnaissance of Tencent in-scope assets for bug bounty program",
            "objective": "Map attack surface: domains, subdomains, APIs, mobile apps, cloud infrastructure",
            "acceptance_criteria": [
                "Subdomain enumeration (500+)",
                "API endpoint discovery (100+)",
                "Mobile app inventory (iOS/Android)",
                "Cloud asset mapping (AWS/GCP/Azure)",
                "Technology stack identification",
                "Scope boundary documentation",
            ],
            "task_type": "reconnaissance",
            "priority": "critical",
            "estimated_hours": 40,
            "assigned_to_id": researchers.get("network").id if researchers.get("network") else special_ops[0].id if special_ops else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["reconnaissance", "network_security", "osint"],
            "verification_risk_level": VerificationRiskLevel.LOW,
            "requires_second_verifier": False,
        },
        # Vulnerability Research Tasks
        {
            "title": "TENCENT-001: Payment Logic Vulnerability Research",
            "description": "Deep dive into payment flows for business logic flaws, race conditions, and authorization bypasses",
            "objective": "Find critical/high payment vulnerabilities like coupon abuse, price manipulation, refund fraud",
            "acceptance_criteria": [
                "Payment flow documentation",
                "Test accounts created",
                "Race condition testing",
                "Authorization matrix testing",
                "At least 1 critical/high finding",
                "Reproducible PoC for each finding",
            ],
            "task_type": "vulnerability_research",
            "priority": "critical",
            "estimated_hours": 60,
            "assigned_to_id": researchers.get("payment").id if researchers.get("payment") else special_ops[0].id if special_ops else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "payment_security", "business_logic"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: API Security Testing",
            "description": "Comprehensive API security testing for BOLA, IDOR, mass assignment, rate limiting bypasses",
            "objective": "Find API authorization and data exposure vulnerabilities across REST/GraphQL APIs",
            "acceptance_criteria": [
                "API schema collection",
                "BOLA/IDOR test matrix",
                "Mass assignment testing",
                "Rate limiting bypass attempts",
                "Authentication/authorization flaws",
                "At least 2 high findings",
            ],
            "task_type": "vulnerability_research",
            "priority": "critical",
            "estimated_hours": 50,
            "assigned_to_id": researchers.get("api").id if researchers.get("api") else special_ops[1].id if len(special_ops) > 1 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "api_security", "graphql_security"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: Mobile Application Security Analysis",
            "description": "Static and dynamic analysis of Tencent mobile apps for vulnerabilities",
            "objective": "Find mobile-specific vulnerabilities: insecure storage, certificate pinning bypass, root detection bypass",
            "acceptance_criteria": [
                "iOS/Android app acquisition",
                "Static analysis (MobSF, custom)",
                "Dynamic analysis (Frida, Objection)",
                "Certificate pinning bypass",
                "Root/jailbreak detection bypass",
                "Insecure data storage findings",
            ],
            "task_type": "vulnerability_research",
            "priority": "high",
            "estimated_hours": 50,
            "assigned_to_id": researchers.get("mobile").id if researchers.get("mobile") else special_ops[2].id if len(special_ops) > 2 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "mobile_security", "reverse_engineering"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: Cloud Infrastructure Security Assessment",
            "description": "Assess cloud infrastructure for misconfigurations, IAM issues, and data exposure",
            "objective": "Find cloud security issues: public buckets, excessive permissions, exposed databases",
            "acceptance_criteria": [
                "Cloud asset inventory",
                "IAM policy analysis",
                "Network configuration review",
                "Data exposure scanning",
                "Infrastructure as Code review",
                "At least 1 critical cloud finding",
            ],
            "task_type": "vulnerability_research",
            "priority": "high",
            "estimated_hours": 40,
            "assigned_to_id": researchers.get("cloud").id if researchers.get("cloud") else special_ops[3].id if len(special_ops) > 3 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "cloud_security", "aws_security"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: AI/ML Model Security Testing",
            "description": "Adversarial testing of AI/ML systems: model extraction, evasion, membership inference",
            "objective": "Find ML-specific vulnerabilities in Tencent's AI services",
            "acceptance_criteria": [
                "ML service identification",
                "Model extraction attempts",
                "Adversarial example generation",
                "Membership inference attacks",
                "Data poisoning assessment",
                "Document all findings with PoC",
            ],
            "task_type": "vulnerability_research",
            "priority": "critical",
            "estimated_hours": 60,
            "assigned_to_id": researchers.get("ai").id if researchers.get("ai") else special_ops[4].id if len(special_ops) > 4 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "ai_security", "adversarial_ml"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: Web Application Security Testing",
            "description": "Traditional web app security: XSS, CSRF, SSRF, SQLi, auth bypasses",
            "objective": "Find web application vulnerabilities in Tencent web properties",
            "acceptance_criteria": [
                "Web application inventory",
                "Authenticated/unauthenticated testing",
                "Client-side security (XSS, CSRF)",
                "Server-side security (SQLi, RCE)",
                "SSRF and XXE testing",
                "Session management flaws",
            ],
            "task_type": "vulnerability_research",
            "priority": "high",
            "estimated_hours": 50,
            "assigned_to_id": researchers.get("web").id if researchers.get("web") else special_ops[5].id if len(special_ops) > 5 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "web_security", "owasp_top10"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: Network & Protocol Analysis",
            "description": "Network-level vulnerability research: protocol fuzzing, MITM, traffic analysis",
            "objective": "Find network protocol vulnerabilities in Tencent services",
            "acceptance_criteria": [
                "Protocol identification",
                "Custom protocol fuzzing",
                "TLS configuration analysis",
                "MITM attack attempts",
                "Service enumeration",
                "Document findings",
            ],
            "task_type": "vulnerability_research",
            "priority": "medium",
            "estimated_hours": 30,
            "assigned_to_id": researchers.get("network").id if researchers.get("network") else special_ops[6].id if len(special_ops) > 6 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "network_security", "protocol_analysis"],
            "verification_risk_level": VerificationRiskLevel.MEDIUM,
            "requires_second_verifier": False,
        },
        {
            "title": "TENCENT-001: Supply Chain & Dependency Analysis",
            "description": "Analyze third-party dependencies for supply chain attacks and vulnerable components",
            "objective": "Find supply chain vulnerabilities: dependency confusion, malicious packages, version pinning",
            "acceptance_criteria": [
                "SBOM generation for target apps",
                "Dependency confusion testing",
                "Known vulnerability scanning (CVE)",
                "Typosquatting assessment",
                "Build pipeline analysis",
                "At least 1 supply chain finding",
            ],
            "task_type": "vulnerability_research",
            "priority": "high",
            "estimated_hours": 35,
            "assigned_to_id": researchers.get("supply").id if researchers.get("supply") else special_ops[7].id if len(special_ops) > 7 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "supply_chain_security", "sbom"],
            "verification_risk_level": VerificationRiskLevel.HIGH,
            "requires_second_verifier": True,
        },
        {
            "title": "TENCENT-001: Cryptographic Implementation Review",
            "description": "Review cryptographic implementations for weaknesses: weak RNG, side channels, protocol downgrades",
            "objective": "Find cryptographic vulnerabilities in Tencent's security implementations",
            "acceptance_criteria": [
                "Crypto library inventory",
                "Random number generator analysis",
                "Side-channel resistance testing",
                "Protocol version downgrade testing",
                "Key management review",
                "Custom crypto implementation review",
            ],
            "task_type": "vulnerability_research",
            "priority": "critical",
            "estimated_hours": 40,
            "assigned_to_id": researchers.get("crypto").id if researchers.get("crypto") else special_ops[8].id if len(special_ops) > 8 else None,
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "cryptography", "crypto_analysis"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
        # Verification & Reporting
        {
            "title": "TENCENT-001: Vulnerability Verification & Reporting",
            "description": "Independent verification of all findings and preparation of bug bounty submissions",
            "objective": "All findings verified, documented, and submitted per platform requirements",
            "acceptance_criteria": [
                "All PoCs verified by second researcher",
                "Impact assessments completed",
                "CVSS scoring with justification",
                "Reports formatted for YesWeHack/HackerOne",
                "Disclosure timeline tracked",
                "Submission confirmations recorded",
            ],
            "task_type": "verification",
            "priority": "critical",
            "estimated_hours": 40,
            "assigned_to_id": researchers.get("verification").id if researchers.get("verification") else (verification_team[0].id if verification_team else None),
            "assigned_by_id": cso.id if cso else None,
            "required_skills": ["vulnerability_research", "evidence_chain", "reporting"],
            "verification_risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second_verifier": True,
        },
    ]

    for task_data in tasks:
        if not task_data.get("assigned_to_id"):
            print(f"  Skipping '{task_data['title']}' - no assignee")
            continue

        try:
            task = await project_service.create_task(
                project_id=project.id,
                **task_data
            )
            created += 1
            print(f"  Created: {task.title}")
        except Exception as e:
            print(f"  Error creating '{task_data['title']}': {e}")

    return created


async def create_milestones(project_service: ProjectService, project: Project) -> int:
    """Create milestones for a project."""
    created = 0

    now = datetime.now(timezone.utc)

    milestones = [
        {
            "name": "Phase 1: Core Detection Engine Complete",
            "description": "Detection engine with provider integrations, model serving, and evaluation harness operational",
            "target_date": now + timedelta(weeks=8),
            "success_criteria": [
                "All 4 modalities (image/video/audio/document) detecting",
                "5+ providers integrated",
                "Model serving at 10K req/s",
                "Evaluation harness running nightly",
                "p99 latency < 100ms achieved",
            ],
        },
        {
            "name": "Phase 2: C2PA & Evidence Chain Complete",
            "description": "Content provenance verification and immutable evidence chains production-ready",
            "target_date": now + timedelta(weeks=14),
            "success_criteria": [
                "C2PA verification passing compliance suite",
                "Evidence chains with blockchain anchoring",
                "Attestation reports court-admissible",
                "Integration with detection pipeline",
            ],
        },
        {
            "name": "Phase 3: API Platform Launch",
            "description": "Public API with SDKs, documentation, and developer portal live",
            "target_date": now + timedelta(weeks=20),
            "success_criteria": [
                "API at 99.99% uptime",
                "3 SDKs published",
                "Developer portal with docs",
                "100+ developers signed up",
                "First paying customer",
            ],
        },
        {
            "name": "Phase 4: AI Safety & Red Team Complete",
            "description": "Constitutional AI models deployed, red team assessment passed",
            "target_date": now + timedelta(weeks=26),
            "success_criteria": [
                "Constitutional AI models in production",
                "Red team assessment: 0 critical findings",
                "Safety benchmarks passing",
                "Interpretability dashboard live",
                "SOC2 Type II audit started",
            ],
        },
    ]

    # Adjust milestones for bug bounty project
    if project.slug == "ai-bug-bounty":
        milestones = [
            {
                "name": "TENCENT-001: Reconnaissance Complete",
                "description": "Full attack surface mapping of Tencent in-scope assets",
                "target_date": now + timedelta(weeks=2),
                "success_criteria": [
                    "500+ subdomains enumerated",
                    "100+ API endpoints discovered",
                    "Mobile apps inventoried",
                    "Cloud assets mapped",
                    "Scope boundaries confirmed",
                ],
            },
            {
                "name": "TENCENT-001: Vulnerability Research Complete",
                "description": "All 10 research areas completed with findings",
                "target_date": now + timedelta(weeks=10),
                "success_criteria": [
                    "Payment logic: 1+ critical/high",
                    "API security: 2+ high",
                    "Mobile: 1+ high",
                    "Cloud: 1+ critical",
                    "AI/ML: 1+ critical",
                    "Web: 2+ high",
                    "Network: documented",
                    "Supply chain: 1+ finding",
                    "Crypto: 1+ critical",
                ],
            },
            {
                "name": "TENCENT-001: Verification & Submission Complete",
                "description": "All findings verified and submitted to bug bounty platforms",
                "target_date": now + timedelta(weeks=14),
                "success_criteria": [
                    "All findings verified by second researcher",
                    "Reports submitted to YesWeHack/HackerOne",
                    "Disclosure timelines tracked",
                    "At least 5 accepted submissions",
                    "Total bounty rewards > $50K",
                ],
            },
        ]

    for ms_data in milestones:
        try:
            milestone = await project_service.create_milestone(
                project_id=project.id,
                **ms_data
            )
            created += 1
            print(f"  Created milestone: {milestone.name} (target: {milestone.target_date.strftime('%Y-%m-%d')})")
        except Exception as e:
            print(f"  Error creating milestone '{ms_data['name']}': {e}")

    return created


async def create_project_budgets(project_service: ProjectService, project: Project) -> int:
    """Create budget allocations for a project."""
    created = 0

    now = datetime.now(timezone.utc)
    period_start = datetime(now.year, now.month, 1, tzinfo=timezone.utc)
    period_end = period_start + timedelta(days=32)
    period_end = period_end.replace(day=1) - timedelta(seconds=1)

    if project.slug == "trustguard-ai":
        budgets = [
            {"name": "Engineering Team", "category": "personnel", "allocated_usd": 2000000.0, "description": "Engineering team (ML, backend, infra)"},
            {"name": "AI Safety & Red Team", "category": "personnel", "allocated_usd": 500000.0, "description": "AI Safety researcher and red team"},
            {"name": "Verification Team", "category": "personnel", "allocated_usd": 400000.0, "description": "Verification team allocation"},
            {"name": "GPU Cluster", "category": "infrastructure", "allocated_usd": 800000.0, "description": "GPU cluster for training (A100/H100)"},
            {"name": "Cloud Infrastructure", "category": "infrastructure", "allocated_usd": 300000.0, "description": "AWS/GCP serving infrastructure"},
            {"name": "Detection Providers", "category": "tools", "allocated_usd": 500000.0, "description": "Third-party detection API costs"},
            {"name": "MLOps Tools", "category": "tools", "allocated_usd": 100000.0, "description": "MLflow, Triton, monitoring tools"},
            {"name": "Compliance", "category": "operations", "allocated_usd": 200000.0, "description": "SOC2, C2PA compliance costs"},
        ]
    else:  # ai-bug-bounty
        budgets = [
            {"name": "Security Researchers", "category": "personnel", "allocated_usd": 1800000.0, "description": "12 specialized security researchers"},
            {"name": "Verification Specialist", "category": "personnel", "allocated_usd": 300000.0, "description": "Verification specialist allocation"},
            {"name": "Security Tools", "category": "tools", "allocated_usd": 200000.0, "description": "Burp Suite Pro, Nuclei, custom tooling"},
            {"name": "Bug Bounty Rewards", "category": "operations", "allocated_usd": 500000.0, "description": "Platform fees and reward reserves"},
            {"name": "Travel & Events", "category": "operations", "allocated_usd": 100000.0, "description": "Conferences, on-site testing"},
        ]

    for budget_data in budgets:
        try:
            budget = await project_service.create_budget(
                project_id=project.id,
                period_start=period_start,
                period_end=period_end,
                **budget_data
            )
            created += 1
            print(f"  Created budget: {budget.name} ({budget.category}) - ${budget.allocated_usd:,.0f}")
        except Exception as e:
            print(f"  Error creating budget '{budget_data['name']}': {e}")

    return created


async def assign_project_employees(project_service: ProjectService, project: Project, employees: list[Employee]) -> int:
    """Assign employees to project."""
    created = 0

    for emp in employees:
        try:
            # Determine role based on job title
            if "Chief" in emp.job_title or "Lead" in emp.job_title:
                role = "lead"
            elif "Senior" in emp.job_title:
                role = "senior"
            elif "Principal" in emp.job_title:
                role = "principal"
            else:
                role = "member"

            allocation = 100 if emp.department_id else 50

            assignment = await project_service.add_project_member(
                project_id=project.id,
                employee_id=emp.id,
                project_role=role,
                allocation_percentage=allocation,
            )
            created += 1
            print(f"  Assigned: {emp.full_name} ({emp.job_title}) as {role} ({allocation}%)")
        except Exception as e:
            print(f"  Error assigning {emp.full_name}: {e}")

    return created


async def main():
    """Main function to set up project management."""
    print("=" * 70)
    print("Phase 6: Project Management Setup")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)
        project_service = ProjectService(session)
        verification_service = VerificationService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        # Get projects
        projects = await get_projects(project_service, company_id)
        print(f"Projects: {len(projects)}")

        # Get all employees
        all_employees = await hr_service.list_employees(company_id, limit=100)

        # Group employees by department/project
        tech_employees = [e for e in all_employees if e.project_access and "trustguard-ai" in e.project_access]
        bounty_employees = [e for e in all_employees if e.project_access and "ai-bug-bounty" in e.project_access]
        verification_employees = [e for e in all_employees if e.department_id]

        # Get department employees
        tech_dept_employees = await get_employees_by_department(hr_service, company_id, "technology")
        special_ops_employees = await get_employees_by_department(hr_service, company_id, "special-ops")
        verification_dept_employees = await get_employees_by_department(hr_service, company_id, "verification")
        ai_safety_employees = await get_employees_by_department(hr_service, company_id, "ai-safety")

        total_tasks = 0
        total_milestones = 0
        total_budgets = 0
        total_assignments = 0

        for project in projects:
            print(f"\n{'='*50}")
            print(f"Setting up: {project.display_name} ({project.slug})")
            print(f"{'='*50}")

            # Build employee map for this project
            if project.slug == "trustguard-ai":
                project_employees = tech_dept_employees + ai_safety_employees + verification_dept_employees
                exec_map = {}
                for e in all_employees:
                    if "Chief Executive" in e.job_title:
                        exec_map["ceo"] = e
                    elif "Chief Technology" in e.job_title:
                        exec_map["cto"] = e
                    elif "Chief Security" in e.job_title:
                        exec_map["cso"] = e
                    elif "Chief Verification" in e.job_title:
                        exec_map["cvo"] = e
                    elif "VP Engineering" in e.job_title or "Principal Engineer" in e.job_title:
                        exec_map["vpe"] = e
                employees_map = {
                    "cto": exec_map.get("cto"),
                    "cso": exec_map.get("cso"),
                    "cvo": exec_map.get("cvo"),
                    "vpe": exec_map.get("vpe"),
                    "tech_team": tech_dept_employees,
                    "verification_team": verification_dept_employees,
                    "ai_safety_team": ai_safety_employees,
                }
                tasks_created = await create_trustguard_ai_tasks(project_service, project, employees_map)
            else:
                project_employees = special_ops_employees + verification_dept_employees
                exec_map = {}
                for e in all_employees:
                    if "Chief Security" in e.job_title:
                        exec_map["cso"] = e
                employees_map = {
                    "cso": exec_map.get("cso"),
                    "special_ops": special_ops_employees,
                    "verification_team": verification_dept_employees,
                }
                tasks_created = await create_bug_bounty_tasks(project_service, project, employees_map)

            total_tasks += tasks_created
            print(f"\n  Created {tasks_created} tasks")

            # Create milestones
            milestones_created = await create_milestones(project_service, project)
            total_milestones += milestones_created
            print(f"  Created {milestones_created} milestones")

            # Create budgets
            budgets_created = await create_project_budgets(project_service, project)
            total_budgets += budgets_created
            print(f"  Created {budgets_created} budget items")

            # Assign employees
            assignments_created = await assign_project_employees(project_service, project, project_employees)
            total_assignments += assignments_created
            print(f"  Assigned {assignments_created} employees")

        # Update project statuses
        print(f"\n{'='*50}")
        print("Updating Project Statuses")
        print(f"{'='*50}")
        for project in projects:
            await project_service.update_project(project.id, {"status": ProjectStatus.ACTIVE})
            print(f"  {project.slug}: {ProjectStatus.ACTIVE.value}")

        print("\n" + "=" * 70)
        print("PHASE 6 PROJECT MANAGEMENT SETUP COMPLETE!")
        print("=" * 70)
        print(f"Total Tasks: {total_tasks}")
        print(f"Total Milestones: {total_milestones}")
        print(f"Total Budget Items: {total_budgets}")
        print(f"Total Employee Assignments: {total_assignments}")


if __name__ == "__main__":
    asyncio.run(main())