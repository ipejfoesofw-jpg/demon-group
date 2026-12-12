#!/usr/bin/env python3
"""
Phase 8: Project Portfolio - Register Projects with Full Metadata

This script enhances the existing projects with comprehensive metadata:
1. Detailed project objectives and success metrics
2. Technical specifications (database schema, API namespace, permissions)
3. Roadmap and milestones alignment
4. Budget tracking and financial controls
5. Team composition and role definitions
"""

import asyncio
from datetime import datetime, timezone, timedelta
from typing import Dict, Any
from uuid import UUID, uuid4

from sqlalchemy import select, and_

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    Project,
    CompanyDepartment,
    Employee,
    ProjectType,
    ProjectStatus,
)
from app.services.hr_service import HRService
from app.services.project_service import ProjectService


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found")
    return company


async def enhance_trustguard_ai_project(project_service: ProjectService, project: Project, company_id: UUID, hr_service: HRService) -> bool:
    """Enhance TrustGuard AI project with full metadata."""
    print(f"\n  Enhancing: {project.display_name} ({project.slug})")

    # Get key employees for roles
    cto = None
    vpe = None
    cvo = None
    all_employees = await hr_service.list_employees(company_id, limit=100)
    for e in all_employees:
        if "Chief Technology" in e.job_title:
            cto = e
        elif "VP Engineering" in e.job_title or "Principal Engineer" in e.job_title:
            vpe = e
        elif "Chief Verification" in e.job_title:
            cvo = e

    update_data = {
        "long_description": """TrustGuard AI is DEMON GROUP's flagship synthetic media detection platform.
It provides enterprise-grade detection of AI-generated content across images, video, audio, and documents
through an ensemble of proprietary models and third-party provider integrations. The platform delivers
court-admissible evidence chains with C2PA provenance verification and blockchain anchoring via OpenTimestamps.

Key differentiators:
- Multi-modal detection (image, video, audio, document)
- Provider-agnostic architecture with 5+ integrated detection APIs
- Sub-100ms p99 latency at 10K req/s scale
- Constitutional AI safety alignment with continuous red teaming
- Immutable evidence chains for legal admissibility
- Developer-first API with Python, TypeScript, and Go SDKs""",

        "project_type": ProjectType.PRODUCT,
        "primary_color": "#00d4aa",
        "secondary_color": "#ffd600",
        "icon": "shield-check",
        "product_url": "https://trustguard.ai",
        "repository_url": "https://github.com/demon-group/trustguard-ai",
        "documentation_url": "https://docs.trustguard.ai",

        "project_manager_id": vpe.id if vpe else cto.id if cto else None,
        "executive_sponsor_id": cto.id if cto else None,

        "objectives": [
            "Launch beta detection API with 4 modalities by Q2 2027",
            "Achieve 99.9% detection accuracy on FaceForensics++ benchmark",
            "Integrate 5+ third-party detection providers",
            "Obtain SOC2 Type II certification by Q3 2027",
            "Reach $50K MRR with 10 enterprise customers by Q4 2027",
            "Publish 3 peer-reviewed papers on detection methodologies",
            "Build developer community of 1000+ active developers",
            "Achieve C2PA compliance certification",
        ],

        "success_metrics": {
            "technical": {
                "detection_accuracy": {"target": 0.999, "current": 0.0, "benchmark": "FaceForensics++"},
                "latency_p99_ms": {"target": 100, "current": 0, "unit": "ms"},
                "throughput_rps": {"target": 10000, "current": 0, "unit": "req/s"},
                "uptime": {"target": 99.99, "current": 0, "unit": "%"},
                "false_positive_rate": {"target": 0.001, "current": 0, "unit": "%"},
            },
            "business": {
                "mrr_usd": {"target": 50000, "current": 5000, "unit": "USD/month"},
                "enterprise_customers": {"target": 10, "current": 2, "unit": "count"},
                "api_developers": {"target": 1000, "current": 50, "unit": "count"},
                "detection_volume_monthly": {"target": 1000000, "current": 10000, "unit": "count"},
            },
            "compliance": {
                "soc2_type2": {"target": True, "current": False, "due": "2027-09-01"},
                "c2pa_certified": {"target": True, "current": False, "due": "2027-06-01"},
                "gdpr_compliant": {"target": True, "current": True, "due": "2026-12-01"},
            },
            "safety": {
                "red_team_critical_findings": {"target": 0, "current": 0, "unit": "count"},
                "constitutional_ai_alignment_score": {"target": 0.95, "current": 0, "unit": "score"},
                "model_drift_detection_latency": {"target": 3600, "current": 0, "unit": "seconds"},
            },
        },

        "roadmap": {
            "Q1_2027": {
                "theme": "Core Engine & Provider Framework",
                "milestones": ["Detection Model Architecture Complete", "Provider Adapter Framework (3 providers)", "Model Serving Infrastructure"],
                "key_deliverables": ["Technical specification v1.0", "Sensity/Reality Defender adapters", "Triton deployment with GPU"],
            },
            "Q2_2027": {
                "theme": "C2PA, Evidence Chain & API Launch",
                "milestones": ["C2PA Verification Pipeline", "Evidence Chain with Merkle Trees", "Public API Beta Launch"],
                "key_deliverables": ["C2PA compliance test vectors passing", "OpenTimestamps anchoring", "FastAPI with JWT auth, rate limiting"],
            },
            "Q3_2027": {
                "theme": "SDKs, Safety & Compliance",
                "milestones": ["Multi-language SDKs (Python, TS, Go)", "Constitutional AI Training", "SOC2 Type II Audit"],
                "key_deliverables": ["SDKs published to registries", "Safety benchmarks passing", "SOC2 audit complete"],
            },
            "Q4_2027": {
                "theme": "Scale & Enterprise Features",
                "milestones": ["Red Team Assessment", "Enterprise SSO/SCIM", "Advanced Analytics Dashboard"],
                "key_deliverables": ["0 critical red team findings", "Okta/Azure AD integration", "Customer-facing analytics"],
            },
        },

        "database_schema": "TrustGuard schema: detection_requests, evidence_chains, provider_configs tables with indexes. Full DDL in docs.",

        "api_namespace": "tg",

        "permissions_config": {
            "roles": {
                "admin": ["*"],
                "developer": ["detections:create", "detections:read", "evidence:read", "models:read"],
                "analyst": ["detections:read", "evidence:read", "reports:create"],
                "viewer": ["detections:read", "evidence:read"],
            },
            "scopes": {
                "detections:create": "Submit content for detection",
                "detections:read": "View detection results",
                "evidence:read": "Access evidence chains and attestations",
                "models:read": "View model metadata and benchmarks",
                "reports:create": "Generate compliance reports",
                "admin:*": "Full administrative access",
            },
            "rate_limits": {
                "free": {"requests_per_minute": 60, "requests_per_day": 10000},
                "pro": {"requests_per_minute": 600, "requests_per_day": 100000},
                "enterprise": {"requests_per_minute": 6000, "requests_per_day": 10000000},
            },
        },

        "allowed_roles": ["admin", "developer", "analyst", "viewer"],

        "restricted_data_categories": ["pii", "biometric", "evidence_chain", "model_weights"],

        "budget_usd": 4800000.0,
        "currency": "USD",
        "target_launch_date": datetime(2027, 6, 30, tzinfo=timezone.utc),
    }

    # Remove None values
    update_data = {k: v for k, v in update_data.items() if v is not None}

    updated = await project_service.update_project(project.id, update_data)
    if updated:
        print(f"    ✓ Updated project metadata")
        return True
    else:
        print(f"    ✗ Failed to update project")
        return False


async def enhance_bug_bounty_project(project_service: ProjectService, project: Project, company_id: UUID, hr_service: HRService) -> bool:
    """Enhance AI Bug Bounty project with full metadata."""
    print(f"\n  Enhancing: {project.display_name} ({project.slug})")

    # Get key employees
    cso = None
    all_employees = await hr_service.list_employees(company_id, limit=100)
    for e in all_employees:
        if "Chief Security" in e.job_title:
            cso = e

    update_data = {
        "long_description": """AI Bug Bounty Division is DEMON GROUP's elite offensive security operation specializing in
AI/ML system vulnerabilities, payment logic flaws, and high-value bug bounty programs. The division operates
as an independent unit within DEMON GROUP with its own P&L, specialized researchers, and dedicated
verification pipeline.

First Operation: TENCENT-001
- Target: Tencent in-scope assets (YesWeHack program)
- Team: 12 specialized security researchers across 10 disciplines
- Focus: Payment logic, API security, mobile, cloud, AI/ML, web, network, supply chain, cryptography
- Verification: Independent second-verifier workflow for all findings
- Goal: $100K+ in bounty rewards within 14 weeks

Core capabilities:
- Deep payment logic vulnerability research (race conditions, auth bypasses)
- API security testing (BOLA, IDOR, GraphQL, mass assignment)
- Mobile application security (iOS/Android, Frida, Objection)
- Cloud infrastructure assessment (AWS/GCP/Azure, IAM, network)
- AI/ML model adversarial testing (extraction, evasion, poisoning)
- Cryptographic implementation review
- Supply chain dependency analysis
- Independent verification & evidence chain for all submissions""",

        "project_type": ProjectType.CLIENT,
        "primary_color": "#ff6b35",
        "secondary_color": "#004e89",
        "icon": "bug-shield",
        "product_url": "https://bugbounty.demongroup.io",
        "repository_url": "https://github.com/demon-group/ai-bug-bounty",
        "documentation_url": "https://docs.demongroup.io/bug-bounty",

        "project_manager_id": cso.id if cso else None,
        "executive_sponsor_id": cso.id if cso else None,

        "objectives": [
            "Complete TENCENT-001 reconnaissance phase (Week 1-2)",
            "Execute 10 vulnerability research workstreams in parallel (Week 3-10)",
            "Achieve independent verification for 100% of findings",
            "Submit 10+ high/critical findings to YesWeHack",
            "Generate $100K+ in bounty rewards from TENCENT-001",
            "Establish repeatable methodology for AI/ML vulnerability research",
            "Build reputation as premier AI security research team",
            "Secure 3 additional bug bounty program partnerships",
        ],

        "success_metrics": {
            "tencent_001": {
                "subdomains_enumerated": {"target": 500, "current": 0, "unit": "count"},
                "api_endpoints_discovered": {"target": 100, "current": 0, "unit": "count"},
                "critical_findings": {"target": 3, "current": 0, "unit": "count"},
                "high_findings": {"target": 7, "current": 0, "unit": "count"},
                "verified_submissions": {"target": 10, "current": 0, "unit": "count"},
                "bounty_rewards_usd": {"target": 100000, "current": 0, "unit": "USD"},
                "disclosure_timeline_days": {"target": 90, "current": 0, "unit": "days"},
            },
            "team": {
                "researcher_utilization": {"target": 85, "current": 0, "unit": "%"},
                "verification_pass_rate": {"target": 95, "current": 0, "unit": "%"},
                "poc_reproducibility": {"target": 100, "current": 0, "unit": "%"},
            },
            "business": {
                "program_partnerships": {"target": 4, "current": 1, "unit": "count"},
                "revenue_per_researcher": {"target": 25000, "current": 0, "unit": "USD/month"},
                "client_retention": {"target": 100, "current": 0, "unit": "%"},
            },
        },

        "roadmap": {
            "Week_1_2": {
                "theme": "Reconnaissance & Asset Mapping",
                "milestones": ["TENCENT-001: Reconnaissance Complete"],
                "key_deliverables": ["Subdomain enumeration (500+)", "API inventory (100+)", "Mobile apps", "Cloud assets", "Scope confirmation"],
            },
            "Week_3_10": {
                "theme": "Vulnerability Research (Parallel Workstreams)",
                "milestones": ["TENCENT-001: Vulnerability Research Complete"],
                "key_deliverables": [
                    "Payment logic: race conditions, auth bypasses",
                    "API security: BOLA, IDOR, GraphQL",
                    "Mobile: storage, pinning, root detection",
                    "Cloud: IAM, network, data exposure",
                    "AI/ML: extraction, evasion, poisoning",
                    "Web: XSS, CSRF, SSRF, SQLi",
                    "Network: protocol fuzzing, TLS",
                    "Supply chain: dependency confusion, SBOM",
                    "Cryptography: RNG, side channels, downgrades",
                ],
            },
            "Week_11_14": {
                "theme": "Verification, Reporting & Submission",
                "milestones": ["TENCENT-001: Verification & Submission Complete"],
                "key_deliverables": [
                    "Second-verifier confirmation for all findings",
                    "YesWeHack formatted reports",
                    "CVSS scoring with justification",
                    "Disclosure timeline tracking",
                    "Submission confirmations",
                ],
            },
            "Month_4_6": {
                "theme": "Program Expansion",
                "milestones": ["3 Additional Program Partnerships", "Methodology Documentation"],
                "key_deliverables": [
                    "Signed agreements with 3 programs",
                    "Published research methodology",
                    "Team scaling plan",
                ],
            },
        },

        "database_schema": "Bug bounty schema: bounty_programs, vulnerability_findings, research_workstreams tables with indexes. Full DDL in docs.",

        "api_namespace": "bb",

        "permissions_config": {
            "roles": {
                "cso": ["*"],
                "lead_researcher": ["findings:create", "findings:read", "findings:update", "workstreams:manage", "programs:read"],
                "researcher": ["findings:create", "findings:read", "workstreams:read", "programs:read"],
                "verifier": ["findings:read", "findings:verify", "evidence:read", "reports:create"],
                "analyst": ["findings:read", "reports:read", "programs:read"],
            },
            "scopes": {
                "findings:create": "Create vulnerability findings",
                "findings:read": "View vulnerability findings",
                "findings:update": "Update own findings",
                "findings:verify": "Verify findings as second verifier",
                "workstreams:manage": "Create and manage research workstreams",
                "workstreams:read": "View workstream progress",
                "programs:read": "View bounty program details",
                "evidence:read": "Access evidence chains",
                "reports:create": "Generate submission reports",
            },
            "data_classification": {
                "finding_details": "restricted",
                "poc_data": "restricted",
                "evidence_chains": "restricted",
                "program_scope": "confidential",
                "bounty_amounts": "confidential",
            },
        },

        "allowed_roles": ["cso", "lead_researcher", "researcher", "verifier", "analyst"],

        "restricted_data_categories": ["vulnerability_details", "poc_exploits", "evidence_chains", "bounty_amounts", "program_scope"],

        "budget_usd": 2900000.0,
        "currency": "USD",
        "target_launch_date": datetime(2027, 3, 31, tzinfo=timezone.utc),
    }

    # Remove None values
    update_data = {k: v for k, v in update_data.items() if v is not None}

    updated = await project_service.update_project(project.id, update_data)
    if updated:
        print(f"    ✓ Updated project metadata")
        return True
    else:
        print(f"    ✗ Failed to update project")
        return False


async def verify_project_integrity(project_service: ProjectService, project: Project) -> Dict[str, Any]:
    """Verify project has all required components."""
    tasks = await project_service.list_tasks(project.id)
    milestones = await project_service.list_milestones(project.id)
    budgets = await project_service.list_budgets(project.id)
    members = await project_service.get_project_members(project.id)

    return {
        "project": project.display_name,
        "slug": project.slug,
        "tasks_count": len(tasks),
        "milestones_count": len(milestones),
        "budgets_count": len(budgets),
        "members_count": len(members),
        "has_long_description": bool(project.long_description and len(project.long_description) > 100),
        "has_objectives": bool(project.objectives and len(project.objectives) > 0),
        "has_success_metrics": bool(project.success_metrics and len(project.success_metrics) > 0),
        "has_roadmap": bool(project.roadmap and len(project.roadmap) > 0),
        "has_database_schema": bool(project.database_schema and len(project.database_schema) > 100),
        "has_permissions": bool(project.permissions_config and len(project.permissions_config) > 0),
        "budget_usd": project.budget_usd,
        "target_launch": project.target_launch_date.isoformat() if project.target_launch_date else None,
    }


async def main():
    """Main function to set up project portfolio."""
    print("=" * 70)
    print("Phase 8: Project Portfolio - Full Metadata Registration")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)
        project_service = ProjectService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        # Get projects
        projects = await project_service.list_projects(company_id)
        print(f"Projects found: {len(projects)}")

        enhanced = 0
        for project in projects:
            if project.slug == "trustguard-ai":
                success = await enhance_trustguard_ai_project(project_service, project, company_id, hr_service)
                if success:
                    enhanced += 1
            elif project.slug == "ai-bug-bounty":
                success = await enhance_bug_bounty_project(project_service, project, company_id, hr_service)
                if success:
                    enhanced += 1

        print(f"\n{'='*50}")
        print("Project Integrity Verification")
        print(f"{'='*50}")

        for project in projects:
            verification = await verify_project_integrity(project_service, project)
            print(f"\n  {verification['project']} ({verification['slug']}):")
            print(f"    Tasks: {verification['tasks_count']}")
            print(f"    Milestones: {verification['milestones_count']}")
            print(f"    Budgets: {verification['budgets_count']}")
            print(f"    Members: {verification['members_count']}")
            print(f"    Budget: ${verification['budget_usd']:,.0f}")
            print(f"    Target Launch: {verification['target_launch']}")
            print(f"    Long Description: {'✓' if verification['has_long_description'] else '✗'}")
            print(f"    Objectives: {'✓' if verification['has_objectives'] else '✗'}")
            print(f"    Success Metrics: {'✓' if verification['has_success_metrics'] else '✗'}")
            print(f"    Roadmap: {'✓' if verification['has_roadmap'] else '✗'}")
            print(f"    Database Schema: {'✓' if verification['has_database_schema'] else '✗'}")
            print(f"    Permissions Config: {'✓' if verification['has_permissions'] else '✗'}")

        print("\n" + "=" * 70)
        print("PHASE 8 PROJECT PORTFOLIO SETUP COMPLETE!")
        print("=" * 70)
        print(f"Projects Enhanced: {enhanced}/{len(projects)}")


if __name__ == "__main__":
    asyncio.run(main())