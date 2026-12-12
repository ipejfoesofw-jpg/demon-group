#!/usr/bin/env python3
"""
Script to create Verification Department employees for DEMON GROUP.

Creates 5 named human specialists as specified:
1. Victor Hayes (DG-0001) - Lead Verification Specialist
2. Nadia Foster (DG-0002) - Senior Verification Engineer
3. Marcus Chen (DG-0003) - Verification Engineer
4. Priya Sharma (DG-0004) - Compliance Verification Specialist
5. James Morrison (DG-0005) - AI Agent Verification Specialist

All employees are assigned to the Verification Department with appropriate skills,
permissions, learning history, and certifications.
"""

import asyncio
import sys
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    CompanyDepartment,
    Employee,
    EmployeeStatus,
    EmploymentType,
    SkillType,
)
from app.services.hr_service import HRService


async def get_or_create_demon_group_company(hr_service: HRService) -> Company:
    """Get or create DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if company:
        print(f"Found existing company: {company.name} ({company.slug})")
        return company

    company = await hr_service.create_company(
        name="DEMON GROUP",
        slug="demon-group",
        legal_name="DEMON GROUP Holdings, LLC",
        description="Parent company for TrustGuard AI and future ventures. Focused on synthetic media detection, AI safety, and verification technologies.",
        mission_statement="To build trustworthy AI systems through rigorous verification, security auditing, and compliance validation.",
        vision_statement="A world where AI-generated content is detectable, verifiable, and accountable.",
        primary_color="#1a1a2e",
        secondary_color="#00d4aa",
        monthly_budget_usd=500000.0,
        total_budget_usd=5000000.0,
    )
    print(f"Created company: {company.name} ({company.slug})")
    return company


async def get_or_create_verification_department(
    hr_service: HRService, company_id: UUID
) -> CompanyDepartment:
    """Get or create Verification Department."""
    departments = await hr_service.list_departments(company_id)
    for dept in departments:
        if dept.slug == "verification":
            print(f"Found existing department: {dept.display_name} ({dept.slug})")
            return dept

    department = await hr_service.create_department(
        company_id=company_id,
        name="Verification Department",
        slug="verification",
        display_name="Verification Department",
        description="Independent verification and validation of all deliverables across DEMON GROUP projects. Ensures security, compliance, and quality standards are met before release.",
        mission="Provide independent, rigorous verification of all code, models, and deliverables to ensure DEMON GROUP maintains the highest standards of security, compliance, and reliability.",
        color="#ff6b35",
        icon="shield-check",
        sort_order=1,
        max_employees=20,
        required_skills=[
            "security auditing",
            "code review",
            "penetration testing",
            "test automation",
            "formal verification",
            "compliance auditing",
            "AI safety",
        ],
        budget_usd=1200000.0,
        performance_metrics={
            "verification_pass_rate": ">= 95%",
            "critical_findings_sla_hours": 24,
            "verification_coverage": "100% of releases",
            "false_positive_rate": "< 5%",
        },
        okrs={
            "objective": "Achieve zero critical vulnerabilities in production releases",
            "key_results": [
                "Verify 100% of production deployments",
                "Reduce verification cycle time to < 4 hours",
                "Achieve 99% verification accuracy",
                "Zero critical findings missed in Q4",
            ],
        },
    )
    print(f"Created department: {department.display_name} ({department.slug})")
    return department


async def create_victor_hayes(
    hr_service: HRService, company_id: UUID, department_id: UUID
) -> Employee:
    """Create Victor Hayes (DG-0001) - Lead Verification Specialist."""
    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id="DG-0001",
        full_name="Victor Hayes",
        email="victor.hayes@demongroup.io",
        preferred_name="Victor",
        pronouns="he/him",
        job_title="Lead Verification Specialist",
        job_description="Leads the Verification Department, overseeing all independent verification activities across DEMON GROUP projects. Responsible for verification strategy, team leadership, and final sign-off on critical releases. Deep expertise in security auditing, code review, and penetration testing.",
        hire_date=datetime(2024, 1, 15, tzinfo=timezone.utc),
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level="lead",
        authority_level="director",
        responsibilities=[
            "Lead and manage the Verification Department team",
            "Define and enforce verification standards and methodologies",
            "Perform security audits and penetration testing on critical systems",
            "Conduct deep code reviews for high-risk components",
            "Approve or reject release candidates based on verification results",
            "Develop threat models for new projects and features",
            "Mentor and train verification engineers",
            "Report verification metrics to executive leadership",
            "Establish and maintain verification tooling and automation",
            "Coordinate with project teams on verification requirements",
        ],
        skills=[
            {
                "name": "security auditing",
                "level": "expert",
                "years_experience": 12,
                "category": "technical",
                "certifications": ["OSCP", "OSCE", "CISSP"],
            },
            {
                "name": "code review",
                "level": "expert",
                "years_experience": 12,
                "category": "technical",
            },
            {
                "name": "penetration testing",
                "level": "expert",
                "years_experience": 10,
                "category": "technical",
                "certifications": ["OSCP", "OSCE", "GPEN"],
            },
            {
                "name": "threat modeling",
                "level": "expert",
                "years_experience": 10,
                "category": "technical",
                "certifications": ["TMT", "STRIDE"],
            },
            {
                "name": "secure architecture review",
                "level": "expert",
                "years_experience": 8,
                "category": "technical",
            },
            {
                "name": "incident response",
                "level": "advanced",
                "years_experience": 7,
                "category": "technical",
            },
            {
                "name": "team leadership",
                "level": "advanced",
                "years_experience": 6,
                "category": "soft",
            },
            {
                "name": "risk assessment",
                "level": "expert",
                "years_experience": 10,
                "category": "domain",
            },
        ],
        learning_history=[
            {
                "title": "Advanced Threat Modeling Workshop",
                "provider": "SANS",
                "completed_at": "2024-03-15",
                "hours": 40,
                "certification": "TMT",
            },
            {
                "title": "Cloud Security Architecture",
                "provider": "AWS Training",
                "completed_at": "2023-11-20",
                "hours": 30,
            },
            {
                "title": "AI/ML Model Security",
                "provider": "Internal Training",
                "completed_at": "2024-06-10",
                "hours": 20,
            },
            {
                "title": "Zero Trust Architecture",
                "provider": "Microsoft",
                "completed_at": "2023-08-05",
                "hours": 25,
            },
        ],
        certifications=[
            {
                "name": "Offensive Security Certified Expert (OSCE)",
                "issuer": "Offensive Security",
                "issued_at": "2018-06-15",
                "expires_at": None,
                "credential_id": "OSCE-12345",
            },
            {
                "name": "Offensive Security Certified Professional (OSCP)",
                "issuer": "Offensive Security",
                "issued_at": "2016-03-22",
                "expires_at": None,
                "credential_id": "OSCP-67890",
            },
            {
                "name": "Certified Information Systems Security Professional (CISSP)",
                "issuer": "(ISC)²",
                "issued_at": "2019-01-10",
                "expires_at": "2027-01-10",
                "credential_id": "CISSP-11111",
            },
            {
                "name": "GIAC Penetration Tester (GPEN)",
                "issuer": "GIAC",
                "issued_at": "2017-09-30",
                "expires_at": "2025-09-30",
                "credential_id": "GPEN-22222",
            },
        ],
        permissions=[
            "verification:read",
            "verification:write",
            "verification:approve",
            "verification:assign",
            "security:audit",
            "security:pentest",
            "code:review",
            "release:approve",
            "release:reject",
            "team:manage",
            "department:configure",
        ],
        denied_permissions=[],
        data_access_level="elevated",
        project_access=["*"],
        is_ai_agent=False,
    )
    print(f"Created employee: {employee.full_name} ({employee.employee_id})")
    return employee


async def create_nadia_foster(
    hr_service: HRService, company_id: UUID, department_id: UUID
) -> Employee:
    """Create Nadia Foster (DG-0002) - Senior Verification Engineer."""
    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id="DG-0002",
        full_name="Nadia Foster",
        email="nadia.foster@demongroup.io",
        preferred_name="Nadia",
        pronouns="she/her",
        job_title="Senior Verification Engineer",
        job_description="Specializes in automated testing, CI/CD verification, and regression testing. Designs and maintains verification pipelines that automatically validate every code change. Expert in test automation frameworks, performance testing, and continuous verification.",
        hire_date=datetime(2024, 2, 1, tzinfo=timezone.utc),
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level="senior",
        authority_level="senior",
        responsibilities=[
            "Design and maintain automated verification pipelines",
            "Implement CI/CD verification gates and quality checks",
            "Develop regression test suites for critical systems",
            "Perform performance and load testing on releases",
            "Create and maintain test automation frameworks",
            "Investigate and triage verification failures",
            "Collaborate with development teams on testability",
            "Define and track verification coverage metrics",
            "Automate security scanning in CI/CD pipelines",
            "Mentor junior verification engineers",
        ],
        skills=[
            {
                "name": "test automation",
                "level": "expert",
                "years_experience": 9,
                "category": "technical",
                "certifications": ["ISTQB Advanced"],
            },
            {
                "name": "CI/CD",
                "level": "expert",
                "years_experience": 8,
                "category": "technical",
                "tools": ["GitHub Actions", "GitLab CI", "Jenkins", "ArgoCD"],
            },
            {
                "name": "regression testing",
                "level": "expert",
                "years_experience": 8,
                "category": "technical",
            },
            {
                "name": "performance testing",
                "level": "advanced",
                "years_experience": 6,
                "category": "technical",
                "tools": ["k6", "Locust", "JMeter"],
            },
            {
                "name": "test architecture",
                "level": "expert",
                "years_experience": 7,
                "category": "technical",
            },
            {
                "name": "contract testing",
                "level": "advanced",
                "years_experience": 5,
                "category": "technical",
                "tools": ["Pact", "Spring Cloud Contract"],
            },
            {
                "name": "test-driven development",
                "level": "expert",
                "years_experience": 9,
                "category": "technical",
            },
            {
                "name": "observability & monitoring",
                "level": "advanced",
                "years_experience": 5,
                "category": "technical",
                "tools": ["Prometheus", "Grafana", "Datadog"],
            },
        ],
        learning_history=[
            {
                "title": "Advanced Test Automation Architecture",
                "provider": "Test Automation University",
                "completed_at": "2024-01-20",
                "hours": 35,
            },
            {
                "title": "Chaos Engineering Practitioner",
                "provider": "Gremlin",
                "completed_at": "2023-09-15",
                "hours": 20,
            },
            {
                "title": "ML Model Testing & Validation",
                "provider": "Internal Training",
                "completed_at": "2024-05-01",
                "hours": 25,
            },
            {
                "title": "GitOps with ArgoCD",
                "provider": "CNCF",
                "completed_at": "2023-11-10",
                "hours": 30,
            },
        ],
        certifications=[
            {
                "name": "ISTQB Advanced Test Automation Engineer",
                "issuer": "ISTQB",
                "issued_at": "2021-04-15",
                "expires_at": None,
                "credential_id": "ISTQB-ATA-33333",
            },
            {
                "name": "Certified Kubernetes Administrator (CKA)",
                "issuer": "CNCF",
                "issued_at": "2022-08-20",
                "expires_at": "2025-08-20",
                "credential_id": "CKA-44444",
            },
            {
                "name": "AWS Certified DevOps Engineer - Professional",
                "issuer": "AWS",
                "issued_at": "2023-02-10",
                "expires_at": "2026-02-10",
                "credential_id": "AWS-DOP-55555",
            },
        ],
        permissions=[
            "verification:read",
            "verification:write",
            "test:execute",
            "test:configure",
            "ci:configure",
            "ci:read",
            "release:read",
            "monitoring:read",
        ],
        denied_permissions=[],
        data_access_level="standard",
        project_access=["*"],
        is_ai_agent=False,
    )
    print(f"Created employee: {employee.full_name} ({employee.employee_id})")
    return employee


async def create_marcus_chen(
    hr_service: HRService, company_id: UUID, department_id: UUID
) -> Employee:
    """Create Marcus Chen (DG-0003) - Verification Engineer."""
    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id="DG-0003",
        full_name="Marcus Chen",
        email="marcus.chen@demongroup.io",
        preferred_name="Marcus",
        pronouns="he/him",
        job_title="Verification Engineer",
        job_description="Specializes in formal verification, model checking, and specification validation. Applies mathematical proofs and formal methods to verify critical system properties. Expert in TLA+, Coq, and other formal verification tools.",
        hire_date=datetime(2024, 3, 10, tzinfo=timezone.utc),
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level="individual_contributor",
        authority_level="standard",
        responsibilities=[
            "Apply formal verification methods to critical algorithms",
            "Write and verify formal specifications in TLA+",
            "Perform model checking on distributed systems",
            "Verify consensus algorithms and state machines",
            "Develop Coq proofs for cryptographic protocols",
            "Validate smart contract and blockchain logic",
            "Create formal models of system behavior",
            "Collaborate with engineers on verifiable designs",
            "Document verification results and proofs",
            "Research new formal verification techniques",
        ],
        skills=[
            {
                "name": "formal verification",
                "level": "expert",
                "years_experience": 7,
                "category": "technical",
            },
            {
                "name": "model checking",
                "level": "expert",
                "years_experience": 6,
                "category": "technical",
                "tools": ["TLA+", "TLC", "Apalache", "Spin"],
            },
            {
                "name": "TLA+",
                "level": "expert",
                "years_experience": 6,
                "category": "technical",
            },
            {
                "name": "Coq",
                "level": "advanced",
                "years_experience": 5,
                "category": "technical",
            },
            {
                "name": "Isabelle/HOL",
                "level": "intermediate",
                "years_experience": 3,
                "category": "technical",
            },
            {
                "name": "distributed systems verification",
                "level": "expert",
                "years_experience": 6,
                "category": "technical",
            },
            {
                "name": "cryptographic protocol verification",
                "level": "advanced",
                "years_experience": 4,
                "category": "technical",
            },
            {
                "name": "specification writing",
                "level": "expert",
                "years_experience": 6,
                "category": "technical",
            },
        ],
        learning_history=[
            {
                "title": "Advanced TLA+ Workshop",
                "provider": "Lamport / Microsoft Research",
                "completed_at": "2023-10-15",
                "hours": 40,
            },
            {
                "title": "Coq Proof Assistant Masterclass",
                "provider": "DeepSpec",
                "completed_at": "2024-02-20",
                "hours": 50,
            },
            {
                "title": "Formal Verification of Blockchain Protocols",
                "provider": "Runtime Verification",
                "completed_at": "2023-06-10",
                "hours": 30,
            },
            {
                "title": "Model Checking with Apalache",
                "provider": "Informal Systems",
                "completed_at": "2024-04-05",
                "hours": 25,
            },
        ],
        certifications=[
            {
                "name": "TLA+ Practitioner Certification",
                "issuer": "Microsoft Research",
                "issued_at": "2022-11-30",
                "expires_at": None,
                "credential_id": "TLA-66666",
            },
            {
                "name": "Coq Formal Verification Certificate",
                "issuer": "DeepSpec / UPenn",
                "issued_at": "2023-05-15",
                "expires_at": None,
                "credential_id": "COQ-77777",
            },
        ],
        permissions=[
            "verification:read",
            "verification:write",
            "formal:verify",
            "model:check",
            "spec:write",
        ],
        denied_permissions=[],
        data_access_level="standard",
        project_access=["trustguard-ai", "ai-bug-bounty"],
        is_ai_agent=False,
    )
    print(f"Created employee: {employee.full_name} ({employee.employee_id})")
    return employee


async def create_priya_sharma(
    hr_service: HRService, company_id: UUID, department_id: UUID
) -> Employee:
    """Create Priya Sharma (DG-0004) - Compliance Verification Specialist."""
    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id="DG-0004",
        full_name="Priya Sharma",
        email="priya.sharma@demongroup.io",
        preferred_name="Priya",
        pronouns="she/her",
        job_title="Compliance Verification Specialist",
        job_description="Specializes in regulatory compliance verification including GDPR, SOC2, ISO27001. Ensures all projects maintain audit trails, data protection compliance, and regulatory adherence. Expert in compliance frameworks and audit preparation.",
        hire_date=datetime(2024, 3, 20, tzinfo=timezone.utc),
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level="senior",
        authority_level="senior",
        responsibilities=[
            "Verify GDPR compliance across all projects",
            "Conduct SOC2 Type II readiness assessments",
            "Validate ISO27001 control implementation",
            "Maintain and verify audit trails for all systems",
            "Perform data protection impact assessments (DPIAs)",
            "Verify privacy by design in new features",
            "Coordinate external audit engagements",
            "Develop compliance verification checklists",
            "Monitor regulatory changes and assess impact",
            "Train teams on compliance requirements",
        ],
        skills=[
            {
                "name": "compliance auditing",
                "level": "expert",
                "years_experience": 10,
                "category": "domain",
                "certifications": ["CISA", "ISO 27001 LA"],
            },
            {
                "name": "GDPR",
                "level": "expert",
                "years_experience": 7,
                "category": "domain",
                "certifications": ["CIPP/E", "CIPM"],
            },
            {
                "name": "SOC2",
                "level": "expert",
                "years_experience": 6,
                "category": "domain",
            },
            {
                "name": "ISO27001",
                "level": "expert",
                "years_experience": 7,
                "category": "domain",
                "certifications": ["ISO 27001 Lead Auditor"],
            },
            {
                "name": "audit trails",
                "level": "expert",
                "years_experience": 8,
                "category": "technical",
            },
            {
                "name": "data protection",
                "level": "expert",
                "years_experience": 7,
                "category": "domain",
            },
            {
                "name": "risk management",
                "level": "advanced",
                "years_experience": 8,
                "category": "domain",
                "certifications": ["CRISC"],
            },
            {
                "name": "policy development",
                "level": "advanced",
                "years_experience": 6,
                "category": "soft",
            },
        ],
        learning_history=[
            {
                "title": "EU AI Act Compliance Practitioner",
                "provider": "IAPP",
                "completed_at": "2024-04-10",
                "hours": 30,
            },
            {
                "title": "Advanced SOC2 Implementation",
                "provider": "AICPA",
                "completed_at": "2023-12-05",
                "hours": 25,
            },
            {
                "title": "Privacy Engineering",
                "provider": "CMU",
                "completed_at": "2024-01-15",
                "hours": 40,
            },
            {
                "title": "ISO 27001:2022 Transition",
                "provider": "BSI",
                "completed_at": "2023-08-20",
                "hours": 20,
            },
        ],
        certifications=[
            {
                "name": "Certified Information Systems Auditor (CISA)",
                "issuer": "ISACA",
                "issued_at": "2018-06-15",
                "expires_at": "2026-06-15",
                "credential_id": "CISA-88888",
            },
            {
                "name": "Certified Information Privacy Professional/Europe (CIPP/E)",
                "issuer": "IAPP",
                "issued_at": "2020-03-10",
                "expires_at": "2025-03-10",
                "credential_id": "CIPPE-99999",
            },
            {
                "name": "Certified Information Privacy Manager (CIPM)",
                "issuer": "IAPP",
                "issued_at": "2021-09-20",
                "expires_at": "2026-09-20",
                "credential_id": "CIPM-101010",
            },
            {
                "name": "ISO 27001 Lead Auditor",
                "issuer": "BSI",
                "issued_at": "2022-01-15",
                "expires_at": "2025-01-15",
                "credential_id": "ISO27001LA-111111",
            },
            {
                "name": "Certified in Risk and Information Systems Control (CRISC)",
                "issuer": "ISACA",
                "issued_at": "2019-11-30",
                "expires_at": "2027-11-30",
                "credential_id": "CRISC-121212",
            },
        ],
        permissions=[
            "verification:read",
            "verification:write",
            "compliance:audit",
            "compliance:read",
            "compliance:write",
            "audit:trail:read",
            "audit:trail:write",
            "privacy:assess",
        ],
        denied_permissions=[],
        data_access_level="elevated",
        project_access=["*"],
        is_ai_agent=False,
    )
    print(f"Created employee: {employee.full_name} ({employee.employee_id})")
    return employee


async def create_james_morrison(
    hr_service: HRService, company_id: UUID, department_id: UUID
) -> Employee:
    """Create James Morrison (DG-0005) - AI Agent Verification Specialist."""
    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id="DG-0005",
        full_name="James Morrison",
        email="james.morrison@demongroup.io",
        preferred_name="James",
        pronouns="he/him",
        job_title="AI Agent Verification Specialist",
        job_description="Specializes in LLM output verification, prompt injection testing, and AI safety validation. Develops verification methodologies for AI-generated content, tests agent behavior against safety boundaries, and performs red teaming on AI systems.",
        hire_date=datetime(2024, 4, 1, tzinfo=timezone.utc),
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level="senior",
        authority_level="senior",
        responsibilities=[
            "Verify LLM outputs for accuracy, safety, and alignment",
            "Design and execute prompt injection attack tests",
            "Develop AI agent behavior verification frameworks",
            "Perform red teaming exercises on AI systems",
            "Validate AI safety guardrails and boundaries",
            "Test for hallucination detection and mitigation",
            "Verify RAG pipeline accuracy and citation quality",
            "Evaluate model robustness against adversarial inputs",
            "Develop automated AI verification test suites",
            "Collaborate with ML engineers on verifiable AI designs",
        ],
        skills=[
            {
                "name": "LLM evaluation",
                "level": "expert",
                "years_experience": 4,
                "category": "technical",
                "tools": ["LangSmith", "PromptLayer", "HumanLoop"],
            },
            {
                "name": "prompt injection testing",
                "level": "expert",
                "years_experience": 3,
                "category": "technical",
            },
            {
                "name": "AI safety",
                "level": "expert",
                "years_experience": 4,
                "category": "domain",
            },
            {
                "name": "red teaming",
                "level": "expert",
                "years_experience": 5,
                "category": "technical",
                "certifications": ["CRTO"],
            },
            {
                "name": "adversarial ML",
                "level": "advanced",
                "years_experience": 3,
                "category": "technical",
            },
            {
                "name": "RAG verification",
                "level": "expert",
                "years_experience": 2,
                "category": "technical",
            },
            {
                "name": "model robustness testing",
                "level": "advanced",
                "years_experience": 3,
                "category": "technical",
            },
            {
                "name": "AI alignment",
                "level": "advanced",
                "years_experience": 2,
                "category": "domain",
            },
        ],
        learning_history=[
            {
                "title": "AI Red Teaming Certification",
                "provider": "MITRE / NIST",
                "completed_at": "2024-02-15",
                "hours": 40,
            },
            {
                "title": "Advanced Prompt Engineering & Security",
                "provider": "Prompt Engineering Institute",
                "completed_at": "2023-11-30",
                "hours": 30,
            },
            {
                "title": "LLM Evaluation Methodologies",
                "provider": "Hugging Face",
                "completed_at": "2024-03-20",
                "hours": 25,
            },
            {
                "title": "Constitutional AI & Alignment",
                "provider": "Anthropic / Alignment Forum",
                "completed_at": "2023-09-10",
                "hours": 35,
            },
        ],
        certifications=[
            {
                "name": "Certified Red Team Operator (CRTO)",
                "issuer": "Zero Point Security",
                "issued_at": "2022-07-15",
                "expires_at": None,
                "credential_id": "CRTO-131313",
            },
            {
                "name": "AI Safety Fundamentals",
                "issuer": "BlueDot Impact",
                "issued_at": "2023-12-01",
                "expires_at": None,
                "credential_id": "AISF-141414",
            },
            {
                "name": "LLM Security Practitioner",
                "issuer": "OWASP",
                "issued_at": "2024-05-20",
                "expires_at": "2026-05-20",
                "credential_id": "OWASP-LLM-151515",
            },
        ],
        permissions=[
            "verification:read",
            "verification:write",
            "ai:verify",
            "ai:redteam",
            "ai:evaluate",
            "prompt:test",
            "model:test",
        ],
        denied_permissions=[],
        data_access_level="elevated",
        project_access=["trustguard-ai", "ai-bug-bounty"],
        is_ai_agent=False,
    )
    print(f"Created employee: {employee.full_name} ({employee.employee_id})")
    return employee


async def main():
    """Main function to create all verification department employees."""
    print("=" * 60)
    print("Creating Verification Department Employees for DEMON GROUP")
    print("=" * 60)

    async with async_session_maker() as session:
        hr_service = HRService(session)

        # Get or create DEMON GROUP company
        company = await get_or_create_demon_group_company(hr_service)
        company_id = company.id

        # Get or create Verification Department
        department = await get_or_create_verification_department(hr_service, company_id)
        department_id = department.id

        print(f"\nCompany ID: {company_id}")
        print(f"Department ID: {department_id}")
        print("\n" + "-" * 60)
        print("Creating employees...")
        print("-" * 60)

        # Create all 5 employees
        employees = []

        employees.append(await create_victor_hayes(hr_service, company_id, department_id))
        employees.append(await create_nadia_foster(hr_service, company_id, department_id))
        employees.append(await create_marcus_chen(hr_service, company_id, department_id))
        employees.append(await create_priya_sharma(hr_service, company_id, department_id))
        employees.append(await create_james_morrison(hr_service, company_id, department_id))

        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"Company: {company.name} ({company.slug})")
        print(f"Department: {department.display_name} ({department.slug})")
        print(f"\nCreated {len(employees)} employees:")
        for emp in employees:
            print(f"  - {emp.employee_id}: {emp.full_name} - {emp.job_title}")

        # Assign Victor as department director
        await hr_service.assign_director(department_id, employees[0].id)
        print(f"\nAssigned {employees[0].full_name} as Department Director")

        print("\n✅ All verification department employees created successfully!")


if __name__ == "__main__":
    asyncio.run(main())