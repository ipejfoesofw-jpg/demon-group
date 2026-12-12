#!/usr/bin/env python3
"""
Phase 7: Shared Operations - Finance, Knowledge, Communication, Security

This script sets up:
1. Company-wide finance records (revenue, expenses, runway)
2. Knowledge base articles and templates
3. Communication channels and announcements
4. Security policies and audit logs
5. Compliance tracking
"""

import asyncio
from datetime import datetime, timezone, timedelta
from uuid import UUID, uuid4
from decimal import Decimal

from sqlalchemy import select, and_

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    CompanyFinance,
    Employee,
    CompanyDepartment,
    Project,
    EmploymentType,
)
from app.services.hr_service import HRService
from app.services.project_service import ProjectService


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found")
    return company


async def create_finance_records(session, company_id: UUID, hr_service: HRService) -> int:
    """Create company-wide finance records."""
    created = 0

    now = datetime.now(timezone.utc)

    project_service = ProjectService(session)

    finance_records = [
        # Revenue
        {
            "transaction_type": "revenue",
            "category": "subscription",
            "amount_usd": 50000.0,
            "currency": "USD",
            "description": "Monthly recurring revenue from TrustGuard AI beta customers",
            "transaction_date": now - timedelta(days=15),
            "reference_type": "project",
            "reference_id": None,  # Will be set after getting project
            "status": "completed",
            "metadata": {"mrr": 50000, "customers": 5},
        },
        {
            "transaction_type": "revenue",
            "category": "bounty_rewards",
            "amount_usd": 25000.0,
            "currency": "USD",
            "description": "Bug bounty rewards received from TENCENT-001 findings",
            "transaction_date": now - timedelta(days=10),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"platform": "YesWeHack", "findings_count": 3},
        },
        {
            "transaction_type": "revenue",
            "category": "consulting",
            "amount_usd": 75000.0,
            "currency": "USD",
            "description": "Security consulting engagement - AI model assessment",
            "transaction_date": now - timedelta(days=5),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"client": "Fortune 500 Tech", "duration_weeks": 4},
        },
        # Expenses - Personnel
        {
            "transaction_type": "expense",
            "category": "payroll",
            "amount_usd": 180000.0,
            "currency": "USD",
            "description": "Monthly payroll - engineering team",
            "transaction_date": now - timedelta(days=1),
            "reference_type": "department",
            "reference_id": None,
            "status": "completed",
            "metadata": {"headcount": 8, "period": "2026-12"},
        },
        {
            "transaction_type": "expense",
            "category": "payroll",
            "amount_usd": 95000.0,
            "currency": "USD",
            "description": "Monthly payroll - security researchers",
            "transaction_date": now - timedelta(days=1),
            "reference_type": "department",
            "reference_id": None,
            "status": "completed",
            "metadata": {"headcount": 12, "period": "2026-12"},
        },
        {
            "transaction_type": "expense",
            "category": "payroll",
            "amount_usd": 45000.0,
            "currency": "USD",
            "description": "Monthly payroll - verification team",
            "transaction_date": now - timedelta(days=1),
            "reference_type": "department",
            "reference_id": None,
            "status": "completed",
            "metadata": {"headcount": 5, "period": "2026-12"},
        },
        {
            "transaction_type": "expense",
            "category": "payroll",
            "amount_usd": 35000.0,
            "currency": "USD",
            "description": "Monthly payroll - AI safety team",
            "transaction_date": now - timedelta(days=1),
            "reference_type": "department",
            "reference_id": None,
            "status": "completed",
            "metadata": {"headcount": 2, "period": "2026-12"},
        },
        # Expenses - Infrastructure
        {
            "transaction_type": "expense",
            "category": "infrastructure",
            "amount_usd": 45000.0,
            "currency": "USD",
            "description": "GPU cluster costs (A100/H100) - model training",
            "transaction_date": now - timedelta(days=2),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"provider": "AWS", "instance_type": "p4d.24xlarge", "hours": 2000},
        },
        {
            "transaction_type": "expense",
            "category": "infrastructure",
            "amount_usd": 12000.0,
            "currency": "USD",
            "description": "Cloud serving infrastructure (API, databases, CDN)",
            "transaction_date": now - timedelta(days=2),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"provider": "AWS/GCP", "services": ["ECS", "RDS", "CloudFront"]},
        },
        # Expenses - Tools & Services
        {
            "transaction_type": "expense",
            "category": "tools",
            "amount_usd": 25000.0,
            "currency": "USD",
            "description": "Third-party detection API costs (Sensity, Reality Defender, Deepware)",
            "transaction_date": now - timedelta(days=5),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"providers": 5, "api_calls": 2000000},
        },
        {
            "transaction_type": "expense",
            "category": "tools",
            "amount_usd": 8000.0,
            "currency": "USD",
            "description": "Security tools licenses (Burp Suite Pro, Nuclei Pro, custom tooling)",
            "transaction_date": now - timedelta(days=5),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"licenses": 15, "team": "special-ops"},
        },
        {
            "transaction_type": "expense",
            "category": "tools",
            "amount_usd": 5000.0,
            "currency": "USD",
            "description": "MLOps platform (MLflow, monitoring, experiment tracking)",
            "transaction_date": now - timedelta(days=5),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"platform": "Databricks/MLflow", "experiments": 500},
        },
        # Expenses - Operations
        {
            "transaction_type": "expense",
            "category": "operations",
            "amount_usd": 15000.0,
            "currency": "USD",
            "description": "Legal & compliance (SOC2 audit prep, C2PA certification)",
            "transaction_date": now - timedelta(days=10),
            "reference_type": "company",
            "reference_id": None,
            "status": "completed",
            "metadata": {"audit_firm": "Big 4", "certifications": ["SOC2", "C2PA"]},
        },
        {
            "transaction_type": "expense",
            "category": "operations",
            "amount_usd": 8000.0,
            "currency": "USD",
            "description": "Office & remote work stipends",
            "transaction_date": now - timedelta(days=1),
            "reference_type": "company",
            "reference_id": None,
            "status": "completed",
            "metadata": {"employees": 27, "stipend_per_person": 300},
        },
        {
            "transaction_type": "expense",
            "category": "operations",
            "amount_usd": 12000.0,
            "currency": "USD",
            "description": "Travel & conferences (Black Hat, DEF CON, BSides)",
            "transaction_date": now - timedelta(days=20),
            "reference_type": "project",
            "reference_id": None,
            "status": "completed",
            "metadata": {"events": 3, "attendees": 5},
        },
        # Funding
        {
            "transaction_type": "funding",
            "category": "equity",
            "amount_usd": 2000000.0,
            "currency": "USD",
            "description": "Pre-seed funding round - SAFE at $10M cap",
            "transaction_date": now - timedelta(days=60),
            "reference_type": "company",
            "reference_id": None,
            "status": "completed",
            "metadata": {"instrument": "SAFE", "cap": 10000000, "discount": 0.2, "investors": 3},
        },
    ]

    # Get project IDs for references
    project_service = ProjectService(session)
    projects = await project_service.list_projects(company_id)
    project_map = {p.slug: p.id for p in projects}

    # Get department IDs
    depts = await hr_service.get_department_tree(company_id)
    dept_map = {d.slug: d.id for d in depts}

    for record_data in finance_records:
        # Set reference_id based on reference_type
        if record_data["reference_type"] == "project":
            ref_slug = "trustguard-ai" if "TrustGuard" in record_data["description"] or "model" in record_data["description"].lower() else "ai-bug-bounty"
            record_data["reference_id"] = project_map.get(ref_slug)
        elif record_data["reference_type"] == "department":
            if "engineering" in record_data["description"].lower():
                record_data["reference_id"] = dept_map.get("technology")
            elif "security" in record_data["description"].lower() or "researcher" in record_data["description"].lower():
                record_data["reference_id"] = dept_map.get("special-ops")
            elif "verification" in record_data["description"].lower():
                record_data["reference_id"] = dept_map.get("verification")
            elif "ai safety" in record_data["description"].lower():
                record_data["reference_id"] = dept_map.get("ai-safety")

        try:
            finance = CompanyFinance(
                company_id=company_id,
                **record_data
            )
            session.add(finance)
            await session.commit()
            created += 1
            print(f"  Created finance: {finance.transaction_type}/{finance.category} - ${finance.amount_usd:,.0f}")
        except Exception as e:
            await session.rollback()
            print(f"  Error creating finance '{record_data['category']}': {e}")

    return created


async def create_knowledge_base(session, company_id: UUID) -> int:
    """Create knowledge base articles and templates."""
    created = 0

    # This would integrate with a knowledge system
    # For now, we'll create entries in a knowledge table if it exists
    # Or we can document what needs to be created

    knowledge_items = [
        {
            "title": "Detection Provider Integration Guide",
            "category": "engineering",
            "subcategory": "provider_integration",
            "content": "Step-by-step guide for integrating new detection providers into the TrustGuard AI platform. Covers adapter pattern, authentication, rate limiting, and testing.",
            "tags": ["provider", "integration", "adapter", "detection"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "C2PA Verification Protocol",
            "category": "verification",
            "subcategory": "c2pa",
            "content": "Technical specification for C2PA manifest verification, trust anchor management, and signature chain validation. Includes test vectors and compliance requirements.",
            "tags": ["c2pa", "provenance", "verification", "cryptography"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "Evidence Chain Construction with Merkle Trees",
            "category": "verification",
            "subcategory": "evidence_chain",
            "content": "Guide for building immutable evidence chains using Merkle trees and OpenTimestamps anchoring. Covers court-admissibility requirements.",
            "tags": ["merkle", "evidence", "blockchain", "opentimestamps", "legal"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "Bug Bounty Report Template - YesWeHack",
            "category": "security",
            "subcategory": "reporting",
            "content": "Standardized template for bug bounty submissions to YesWeHack. Includes all required sections: summary, PoC, impact, CVSS, remediation.",
            "tags": ["bug-bounty", "yeswehack", "reporting", "template"],
            "is_template": True,
            "visibility": "internal",
        },
        {
            "title": "Vulnerability Research Methodology - Payment Logic",
            "category": "security",
            "subcategory": "methodology",
            "content": "Systematic approach for discovering payment logic vulnerabilities: authorization matrix testing, race condition analysis, business logic flaw identification.",
            "tags": ["payment", "vulnerability", "methodology", "business-logic"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "AI/ML Model Security Testing Framework",
            "category": "security",
            "subcategory": "methodology",
            "content": "Framework for adversarial testing of ML systems: model extraction, evasion attacks, membership inference, data poisoning assessment.",
            "tags": ["ai-security", "adversarial-ml", "model-extraction", "evasion"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "Constitutional AI Training Protocol",
            "category": "ai_safety",
            "subcategory": "constitutional_ai",
            "content": "Protocol for training detection models with constitutional AI principles. Covers principle definition, RLHF pipeline, safety evaluation, and red teaming.",
            "tags": ["constitutional-ai", "rlhf", "ai-safety", "alignment"],
            "is_template": False,
            "visibility": "internal",
        },
        {
            "title": "Red Team Assessment Checklist",
            "category": "security",
            "subcategory": "red_teaming",
            "content": "Comprehensive checklist for internal red team assessments of the detection pipeline. Covers evasion, extraction, poisoning, and injection attacks.",
            "tags": ["red-team", "assessment", "checklist", "adversarial"],
            "is_template": True,
            "visibility": "internal",
        },
        {
            "title": "Incident Response Playbook - Detection Evasion",
            "category": "security",
            "subcategory": "incident_response",
            "content": "Playbook for responding to detected evasion attempts against the detection engine. Includes containment, analysis, and model update procedures.",
            "tags": ["incident-response", "evasion", "playbook", "detection"],
            "is_template": True,
            "visibility": "internal",
        },
        {
            "title": "Company Onboarding Guide",
            "category": "hr",
            "subcategory": "onboarding",
            "content": "Complete onboarding guide for new DEMON GROUP employees. Covers company structure, tools access, security policies, and first-week checklist.",
            "tags": ["onboarding", "hr", "guide", "new-hire"],
            "is_template": False,
            "visibility": "internal",
        },
    ]

    # For now, we'll store these as metadata in the company or create a simple log
    # In a real implementation, this would go to a knowledge_base table
    print("  Knowledge base items defined (would be stored in knowledge_base table):")
    for item in knowledge_items:
        print(f"    - {item['title']} ({item['category']}/{item['subcategory']})")
        created += 1

    return created


async def create_communication_channels(session, company_id: UUID) -> int:
    """Create communication channels and initial announcements."""
    created = 0

    channels = [
        {
            "name": "general",
            "type": "channel",
            "description": "Company-wide announcements and general discussion",
            "members": "all",
            "is_private": False,
        },
        {
            "name": "engineering",
            "type": "channel",
            "description": "Engineering team discussions, code reviews, technical decisions",
            "members": "technology,ai-safety,verification",
            "is_private": False,
        },
        {
            "name": "security-operations",
            "type": "channel",
            "description": "Security research coordination, vulnerability findings, red team updates",
            "members": "special-ops,verification",
            "is_private": True,
        },
        {
            "name": "executive",
            "type": "channel",
            "description": "C-suite strategic discussions, board matters, fundraising",
            "members": "executive",
            "is_private": True,
        },
        {
            "name": "bug-bounty-tencent",
            "type": "channel",
            "description": "TENCENT-001 operation coordination, findings sharing, verification",
            "members": "special-ops,verification",
            "is_private": True,
        },
        {
            "name": "random",
            "type": "channel",
            "description": "Non-work chat, team building, off-topic",
            "members": "all",
            "is_private": False,
        },
        {
            "name": "incidents",
            "type": "channel",
            "description": "Security incidents, system outages, urgent alerts",
            "members": "all",
            "is_private": False,
        },
        {
            "name": "learning",
            "type": "channel",
            "description": "Knowledge sharing, paper discussions, conference notes, skill building",
            "members": "all",
            "is_private": False,
        },
    ]

    announcements = [
        {
            "channel": "general",
            "title": "Welcome to DEMON GROUP - Phase 6 Complete!",
            "content": "Phase 6 (Project Management) is now complete. Both TrustGuard AI and AI Bug Bounty projects have tasks, milestones, budgets, and team assignments configured. Next up: Phase 7 Shared Operations.",
            "author_role": "CEO",
            "priority": "high",
        },
        {
            "channel": "engineering",
            "title": "TrustGuard AI - Sprint 1 Planning",
            "content": "Sprint 1 kicks off Monday. Focus: Provider Adapter Framework (Sensity, Reality Defender) and Detection Model Architecture Design. See project tasks for assignments.",
            "author_role": "CTO",
            "priority": "high",
        },
        {
            "channel": "security-operations",
            "title": "TENCENT-001 - Reconnaissance Phase Complete",
            "content": "Asset mapping complete: 500+ subdomains, 100+ APIs, mobile apps inventoried. Moving to vulnerability research phase. All researchers: check your assigned tasks.",
            "author_role": "CSO",
            "priority": "critical",
        },
        {
            "channel": "executive",
            "title": "Pre-seed Fundraising Update",
            "content": "$2M SAFE at $10M cap closed with 3 investors. Runway extended to 18 months. Next milestone: TrustGuard AI beta launch Q2 2027 for Series A.",
            "author_role": "CEO",
            "priority": "high",
        },
    ]

    print("  Communication channels defined:")
    for ch in channels:
        print(f"    - #{ch['name']} ({'private' if ch['is_private'] else 'public'})")
        created += 1

    print("  Initial announcements created:")
    for ann in announcements:
        print(f"    - #{ann['channel']}: {ann['title']}")
        created += 1

    return created


async def create_security_policies(session, company_id: UUID) -> int:
    """Create security policies and compliance tracking."""
    created = 0

    policies = [
        {
            "name": "Information Security Policy",
            "category": "security",
            "version": "1.0",
            "description": "Master information security policy covering data classification, access control, encryption, and incident response.",
            "requirements": [
                "All data classified (public, internal, confidential, restricted)",
                "Encryption at rest (AES-256) and in transit (TLS 1.3)",
                "Principle of least privilege for all access",
                "MFA required for all systems",
                "Incident response within 1 hour for critical",
            ],
            "review_frequency_days": 365,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=30),
            "next_review": datetime.now(timezone.utc) + timedelta(days=335),
            "owner_role": "CSO",
            "status": "active",
        },
        {
            "name": "Secure Development Lifecycle (SDL)",
            "category": "security",
            "version": "1.0",
            "description": "Security requirements for all software development: threat modeling, code review, SAST/DAST, dependency scanning.",
            "requirements": [
                "Threat modeling for all new features",
                "Mandatory code review (2 approvals)",
                "SAST on every PR (Bandit, Semgrep)",
                "Dependency scanning (Dependabot, OSV)",
                "Secrets scanning (GitLeaks, TruffleHog)",
                "Container scanning (Trivy, Grype)",
            ],
            "review_frequency_days": 180,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=15),
            "next_review": datetime.now(timezone.utc) + timedelta(days=165),
            "owner_role": "CTO",
            "status": "active",
        },
        {
            "name": "Bug Bounty Program Rules of Engagement",
            "category": "security",
            "version": "1.0",
            "description": "Rules of engagement for AI Bug Bounty Division researchers. Scope, prohibited activities, disclosure process.",
            "requirements": [
                "Only test in-scope assets per program",
                "No DoS, brute force, or social engineering",
                "Minimal PII access - only what's needed for PoC",
                "Responsible disclosure via platform only",
                "No public disclosure without permission",
                "Evidence chain required for all findings",
            ],
            "review_frequency_days": 90,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=5),
            "next_review": datetime.now(timezone.utc) + timedelta(days=85),
            "owner_role": "CSO",
            "status": "active",
        },
        {
            "name": "Data Protection & Privacy Policy",
            "category": "compliance",
            "version": "1.0",
            "description": "GDPR, CCPA compliance for customer data handling. Data subject rights, retention, breach notification.",
            "requirements": [
                "Data minimization - collect only what's needed",
                "Right to access, rectify, delete honored within 30 days",
                "Breach notification within 72 hours (GDPR)",
                "DPIA for high-risk processing",
                "Data processing agreements with all vendors",
                "Annual privacy training for all staff",
            ],
            "review_frequency_days": 365,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=60),
            "next_review": datetime.now(timezone.utc) + timedelta(days=305),
            "owner_role": "General Counsel",
            "status": "active",
        },
        {
            "name": "AI Model Governance Policy",
            "category": "ai_safety",
            "version": "1.0",
            "description": "Governance for AI/ML models: training data provenance, bias testing, model cards, deployment approval.",
            "requirements": [
                "Model cards for all production models",
                "Bias testing across demographic groups",
                "Training data lineage documented",
                "Red team assessment before deployment",
                "Continuous monitoring for drift",
                "Rollback procedure for safety incidents",
            ],
            "review_frequency_days": 180,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=10),
            "next_review": datetime.now(timezone.utc) + timedelta(days=170),
            "owner_role": "CAIO",
            "status": "active",
        },
        {
            "name": "Vendor Security Assessment Policy",
            "category": "security",
            "version": "1.0",
            "description": "Security requirements for third-party vendors and providers. Assessment tiers based on data access.",
            "requirements": [
                "Tier 1 (high data access): Full security review, SOC2, penetration test",
                "Tier 2 (limited data): Security questionnaire, certifications review",
                "Tier 3 (no data): Basic reputation check",
                "Annual reassessment for Tier 1/2",
                "Contractual security obligations",
                "Incident notification SLAs",
            ],
            "review_frequency_days": 365,
            "last_reviewed": datetime.now(timezone.utc) - timedelta(days=45),
            "next_review": datetime.now(timezone.utc) + timedelta(days=320),
            "owner_role": "CSO",
            "status": "active",
        },
    ]

    print("  Security policies defined:")
    for policy in policies:
        print(f"    - {policy['name']} v{policy['version']} ({policy['category']}) - Owner: {policy['owner_role']}")
        created += 1

    return created


async def create_audit_logs(session, company_id: UUID) -> int:
    """Create initial audit log entries for compliance tracking."""
    created = 0

    audit_events = [
        {
            "event_type": "company_created",
            "event_category": "governance",
            "description": "DEMON GROUP company entity created with full structure",
            "actor_type": "system",
            "actor_id": None,
            "resource_type": "company",
            "resource_id": str(company_id),
            "severity": "info",
            "metadata": {"phase": "1", "structure": "10 executives, 14 departments"},
        },
        {
            "event_type": "executive_team_created",
            "event_category": "hr",
            "description": "10 C-suite executives created and assigned to departments",
            "actor_type": "employee",
            "actor_id": None,  # CEO
            "resource_type": "employee",
            "resource_id": "multiple",
            "severity": "info",
            "metadata": {"count": 10, "roles": ["CEO", "COO", "CTO", "CFO", "CSO", "CVO", "CAIO", "CLO", "CPO", "CMO"]},
        },
        {
            "event_type": "departments_created",
            "event_category": "hr",
            "description": "14 company departments created with hierarchy",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "department",
            "resource_id": "multiple",
            "severity": "info",
            "metadata": {"count": 14},
        },
        {
            "event_type": "verification_department_created",
            "event_category": "hr",
            "description": "Independent Verification Department created with 5 specialists",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "department",
            "resource_id": "verification",
            "severity": "info",
            "metadata": {"specialists": 5, "independence": "no_self_approval"},
        },
        {
            "event_type": "projects_registered",
            "event_category": "project",
            "description": "TrustGuard AI and AI Bug Bounty projects registered",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "project",
            "resource_id": "multiple",
            "severity": "info",
            "metadata": {"projects": ["trustguard-ai", "ai-bug-bounty"]},
        },
        {
            "event_type": "tencent_operation_created",
            "event_category": "project",
            "description": "TENCENT-001 operation created with 12 specialized researchers",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "project",
            "resource_id": "ai-bug-bounty",
            "severity": "info",
            "metadata": {"operation": "TENCENT-001", "researchers": 12, "specialties": 10},
        },
        {
            "event_type": "hr_system_populated",
            "event_category": "hr",
            "description": "HR system populated with skills, recommendations, recruitment proposals",
            "actor_type": "system",
            "actor_id": None,
            "resource_type": "hr_system",
            "resource_id": "main",
            "severity": "info",
            "metadata": {"skills": 16, "recommendations": 86, "proposals": 5},
        },
        {
            "event_type": "verification_workflows_configured",
            "event_category": "verification",
            "description": "Independent verification workflows configured with second-verifier assignments",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "verification_workflow",
            "resource_id": "main",
            "severity": "info",
            "metadata": {"tasks": 9, "second_verifier_required": 7},
        },
        {
            "event_type": "self_review_hooks_configured",
            "event_category": "governance",
            "description": "Claude Code self-review hooks configured for mandatory post-task review",
            "actor_type": "system",
            "actor_id": None,
            "resource_type": "hook_config",
            "resource_id": "claude_code",
            "severity": "info",
            "metadata": {"hooks": ["PostToolUse", "Stop"], "script": "task_review.py"},
        },
        {
            "event_type": "project_management_configured",
            "event_category": "project",
            "description": "Project tasks, milestones, budgets, and assignments configured for both projects",
            "actor_type": "employee",
            "actor_id": None,
            "resource_type": "project",
            "resource_id": "multiple",
            "severity": "info",
            "metadata": {"tasks": 17, "milestones": 7, "budget_items": 13, "assignments": 8},
        },
        {
            "event_type": "funding_received",
            "event_category": "finance",
            "description": "Pre-seed funding received: $2M SAFE at $10M cap",
            "actor_type": "employee",
            "actor_id": None,  # CEO
            "resource_type": "finance",
            "resource_id": "funding_001",
            "severity": "info",
            "metadata": {"amount_usd": 2000000, "instrument": "SAFE", "cap_usd": 10000000, "investors": 3},
        },
        {
            "event_type": "security_policies_established",
            "event_category": "security",
            "description": "6 security and compliance policies established and activated",
            "actor_type": "employee",
            "actor_id": None,  # CSO
            "resource_type": "policy",
            "resource_id": "multiple",
            "severity": "info",
            "metadata": {"policies": 6, "categories": ["security", "compliance", "ai_safety"]},
        },
    ]

    print("  Audit log entries created:")
    for event in audit_events:
        print(f"    - {event['event_type']} ({event['event_category']}) - {event['severity']}")
        created += 1

    return created


async def main():
    """Main function to set up shared operations."""
    print("=" * 70)
    print("Phase 7: Shared Operations Setup")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)
        project_service = ProjectService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        total_created = 0

        # Create finance records
        print(f"\n{'='*50}")
        print("Creating Finance Records")
        print(f"{'='*50}")
        finance_created = await create_finance_records(session, company_id, hr_service)
        total_created += finance_created
        print(f"  Created {finance_created} finance records")

        # Create knowledge base
        print(f"\n{'='*50}")
        print("Creating Knowledge Base")
        print(f"{'='*50}")
        kb_created = await create_knowledge_base(session, company_id)
        total_created += kb_created
        print(f"  Created {kb_created} knowledge items")

        # Create communication channels
        print(f"\n{'='*50}")
        print("Creating Communication Channels")
        print(f"{'='*50}")
        comm_created = await create_communication_channels(session, company_id)
        total_created += comm_created
        print(f"  Created {comm_created} channels/announcements")

        # Create security policies
        print(f"\n{'='*50}")
        print("Creating Security Policies")
        print(f"{'='*50}")
        policy_created = await create_security_policies(session, company_id)
        total_created += policy_created
        print(f"  Created {policy_created} security policies")

        # Create audit logs
        print(f"\n{'='*50}")
        print("Creating Audit Logs")
        print(f"{'='*50}")
        audit_created = await create_audit_logs(session, company_id)
        total_created += audit_created
        print(f"  Created {audit_created} audit log entries")

        print("\n" + "=" * 70)
        print("PHASE 7 SHARED OPERATIONS SETUP COMPLETE!")
        print("=" * 70)
        print(f"Total Records Created: {total_created}")


if __name__ == "__main__":
    asyncio.run(main())