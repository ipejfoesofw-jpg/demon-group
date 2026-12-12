#!/usr/bin/env python3
"""
Script to create the Executive Team and all 14 departments for DEMON GROUP.

Executive Positions (10):
1. CEO - Chief Executive Officer
2. COO - Chief Operating Officer
3. CTO - Chief Technology Officer
4. CFO - Chief Financial Officer
5. CHRO - Chief Human Resources Officer
6. CVO - Chief Verification Officer
7. CSO - Chief Security Officer
8. CPO - Chief Product Officer
9. CMO - Chief Marketing Officer
10. CRO - Chief Revenue Officer

14 Departments:
1. Executive Office (CEO)
2. Operations (COO)
3. Technology/Engineering (CTO)
4. Finance (CFO)
5. Human Resources (CHRO)
6. Verification (CVO) - already exists
7. Security (CSO)
8. Product (CPO)
9. Marketing (CMO)
10. Revenue/Sales (CRO)
11. Legal/Compliance
12. Research & Development
13. AI Safety & Alignment
14. Special Operations (Bug Bounty)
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


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found. Run create_verification_employees.py first.")
    return company


async def get_verification_department(hr_service: HRService, company_id: UUID) -> CompanyDepartment:
    """Get existing Verification Department."""
    departments = await hr_service.list_departments(company_id)
    for dept in departments:
        if dept.slug == "verification":
            return dept
    raise ValueError("Verification Department not found")


async def create_department(
    hr_service: HRService,
    company_id: UUID,
    name: str,
    slug: str,
    display_name: str,
    description: str,
    mission: str,
    color: str,
    icon: str,
    sort_order: int,
    max_employees: int,
    required_skills: list,
    budget_usd: float,
    performance_metrics: dict,
    okrs: dict,
    director_id: UUID = None,
    deputy_director_id: UUID = None,
    parent_department_id: UUID = None,
) -> CompanyDepartment:
    """Create or get existing department."""
    departments = await hr_service.get_department_tree(company_id)
    for dept in departments:
        if dept.slug == slug:
            print(f"Found existing department: {dept.display_name} ({dept.slug})")
            return dept

    department = await hr_service.create_department(
        company_id=company_id,
        name=name,
        slug=slug,
        display_name=display_name,
        description=description,
        mission=mission,
        color=color,
        icon=icon,
        sort_order=sort_order,
        max_employees=max_employees,
        required_skills=required_skills,
        budget_usd=budget_usd,
        performance_metrics=performance_metrics,
        okrs=okrs,
        director_id=director_id,
        deputy_director_id=deputy_director_id,
        parent_department_id=parent_department_id,
    )
    print(f"Created department: {department.display_name} ({department.slug})")
    return department


async def create_executive(
    hr_service: HRService,
    company_id: UUID,
    employee_id: str,
    full_name: str,
    email: str,
    preferred_name: str,
    pronouns: str,
    job_title: str,
    job_description: str,
    hire_date: datetime,
    department_id: UUID,
    role_level: str,
    authority_level: str,
    responsibilities: list,
    skills: list,
    learning_history: list,
    certifications: list,
    permissions: list,
    data_access_level: str,
    project_access: list,
    reports_to_id: UUID = None,
) -> Employee:
    """Create an executive employee or get existing one."""
    # Check if employee already exists (by employee_id or email)
    existing = await hr_service.get_employee_by_employee_id(company_id, employee_id)
    if existing:
        print(f"Found existing executive: {existing.full_name} ({existing.employee_id}) - {existing.job_title}")
        return existing

    existing = await hr_service.get_employee_by_email(company_id, email)
    if existing:
        print(f"Found existing executive: {existing.full_name} ({existing.employee_id}) - {existing.job_title} (by email)")
        return existing

    employee = await hr_service.create_employee(
        company_id=company_id,
        employee_id=employee_id,
        full_name=full_name,
        email=email,
        preferred_name=preferred_name,
        pronouns=pronouns,
        job_title=job_title,
        job_description=job_description,
        hire_date=hire_date,
        department_id=department_id,
        employment_type=EmploymentType.FULL_TIME,
        role_level=role_level,
        authority_level=authority_level,
        responsibilities=responsibilities,
        skills=skills,
        learning_history=learning_history,
        certifications=certifications,
        permissions=permissions,
        denied_permissions=[],
        data_access_level=data_access_level,
        project_access=project_access,
        is_ai_agent=False,
        reports_to_id=reports_to_id,
    )
    print(f"Created executive: {employee.full_name} ({employee.employee_id}) - {job_title}")
    return employee


async def create_all_departments(hr_service: HRService, company_id: UUID, exec_ids: dict) -> dict:
    """Create all 14 departments."""
    departments = {}

    # 1. Executive Office (CEO)
    departments["executive"] = await create_department(
        hr_service, company_id,
        name="Executive Office",
        slug="executive",
        display_name="Executive Office",
        description="Office of the CEO and executive leadership. Sets company strategy, vision, and overall direction.",
        mission="Provide strategic leadership and governance for DEMON GROUP and all portfolio companies.",
        color="#1a1a2e",
        icon="crown",
        sort_order=0,
        max_employees=10,
        required_skills=["strategic leadership", "corporate governance", "capital allocation", "board management"],
        budget_usd=2000000.0,
        performance_metrics={
            "strategic_objectives_achieved": ">= 80%",
            "shareholder_value_growth": ">= 25% YoY",
            "portfolio_company_success_rate": ">= 70%",
        },
        okrs={
            "objective": "Build DEMON GROUP into a leading AI safety conglomerate",
            "key_results": [
                "Launch 3 portfolio companies by Q4 2026",
                "Achieve $10M ARR across portfolio",
                "Build executive team with 10 C-suite leaders",
                "Establish board with 5 independent directors",
            ],
        },
        director_id=exec_ids.get("ceo"),
    )

    # 2. Operations (COO)
    departments["operations"] = await create_department(
        hr_service, company_id,
        name="Operations",
        slug="operations",
        display_name="Operations",
        description="Company-wide operations, processes, and execution excellence. Manages OKRs, operating cadence, and cross-functional coordination.",
        mission="Ensure flawless execution of strategy through operational excellence, clear accountability, and measurable outcomes.",
        color="#16a34a",
        icon="cog",
        sort_order=1,
        max_employees=30,
        required_skills=["operations management", "OKRs", "process optimization", "program management", "vendor management"],
        budget_usd=1500000.0,
        performance_metrics={
            "operating_cadence_adherence": "100%",
            "cross_team_dependency_resolution": "< 48 hours",
            "process_efficiency_improvement": ">= 15% YoY",
        },
        okrs={
            "objective": "Build world-class operating system for DEMON GROUP",
            "key_results": [
                "Implement OKR framework across all departments",
                "Reduce cross-team dependency resolution to < 24 hours",
                "Achieve 95% on-time delivery for key initiatives",
                "Standardize operating cadence (weekly/monthly/quarterly)",
            ],
        },
        director_id=exec_ids.get("coo"),
    )

    # 3. Technology/Engineering (CTO)
    departments["technology"] = await create_department(
        hr_service, company_id,
        name="Technology & Engineering",
        slug="technology",
        display_name="Technology & Engineering",
        description="All engineering, architecture, infrastructure, and technical strategy. Owns the technical vision and execution across portfolio companies.",
        mission="Build scalable, secure, and innovative technology platforms that power DEMON GROUP's AI safety mission.",
        color="#2563eb",
        icon="cpu",
        sort_order=2,
        max_employees=50,
        required_skills=["software architecture", "distributed systems", "ML/AI engineering", "cloud infrastructure", "DevOps", "security engineering"],
        budget_usd=3000000.0,
        performance_metrics={
            "deployment_frequency": "daily",
            "lead_time_changes": "< 1 hour",
            "change_failure_rate": "< 5%",
            "mttr": "< 30 minutes",
            "system_uptime": ">= 99.99%",
        },
        okrs={
            "objective": "Build the world's most advanced synthetic media detection platform",
            "key_results": [
                "Achieve < 100ms detection latency at scale",
                "Support 10M+ daily API requests",
                "Integrate 20+ detection providers",
                "Zero critical security incidents",
            ],
        },
        director_id=exec_ids.get("cto"),
    )

    # 4. Finance (CFO)
    departments["finance"] = await create_department(
        hr_service, company_id,
        name="Finance",
        slug="finance",
        display_name="Finance",
        description="Financial planning, accounting, treasury, fundraising, and investor relations. Ensures financial health and compliance.",
        mission="Maximize shareholder value through disciplined capital allocation, transparent reporting, and strategic financial leadership.",
        color="#ea580c",
        icon="dollar-sign",
        sort_order=3,
        max_employees=15,
        required_skills=["financial modeling", "fundraising", "accounting", "treasury management", "investor relations", "FP&A"],
        budget_usd=1000000.0,
        performance_metrics={
            "runway_months": ">= 24",
            "budget_variance": "< 5%",
            "fundraising_success_rate": "100%",
            "audit_opinion": "clean",
        },
        okrs={
            "objective": "Secure Series A funding and achieve financial discipline",
            "key_results": [
                "Close $15M Series A at $100M+ valuation",
                "Implement rolling 18-month cash flow forecasting",
                "Achieve < 3% budget variance quarterly",
                "Build investor relations program with quarterly updates",
            ],
        },
        director_id=exec_ids.get("cfo"),
    )

    # 5. Human Resources (CHRO)
    departments["hr"] = await create_department(
        hr_service, company_id,
        name="Human Resources",
        slug="hr",
        display_name="Human Resources",
        description="Talent acquisition, people operations, compensation, learning & development, culture, and employee experience.",
        mission="Attract, develop, and retain world-class talent while building a culture of excellence, innovation, and accountability.",
        color="#9333ea",
        icon="users",
        sort_order=4,
        max_employees=20,
        required_skills=["talent acquisition", "compensation design", "L&D", "employee relations", "org design", "culture building"],
        budget_usd=1200000.0,
        performance_metrics={
            "time_to_fill_critical_roles": "< 60 days",
            "employee_retention": ">= 90%",
            "eNPS": ">= 50",
            "diversity_hiring": ">= 40% underrepresented",
        },
        okrs={
            "objective": "Build the most talented team in AI safety",
            "key_results": [
                "Hire 10 C-suite executives by Q2 2026",
                "Achieve 95% employee retention",
                "Launch leadership development program",
                "Implement competency framework for all roles",
            ],
        },
        director_id=exec_ids.get("chro"),
    )

    # 6. Verification (CVO) - already exists, just get it
    verification_dept = await get_verification_department(hr_service, company_id)
    departments["verification"] = verification_dept

    # 7. Security (CSO)
    departments["security"] = await create_department(
        hr_service, company_id,
        name="Security",
        slug="security",
        display_name="Security",
        description="Information security, application security, physical security, and security operations. Protects all assets and ensures compliance.",
        mission="Safeguard DEMON GROUP's intellectual property, customer data, and operational continuity through proactive security.",
        color="#dc2626",
        icon="shield",
        sort_order=6,
        max_employees=25,
        required_skills=["application security", "cloud security", "incident response", "threat intelligence", "compliance", "red teaming"],
        budget_usd=2000000.0,
        performance_metrics={
            "critical_vulnerabilities_sla": "< 24 hours",
            "security_incidents": "0 critical",
            "phishing_simulation_click_rate": "< 5%",
            "compliance_audit_score": "100%",
        },
        okrs={
            "objective": "Achieve best-in-class security posture",
            "key_results": [
                "Obtain SOC2 Type II certification",
                "Implement zero-trust architecture",
                "Achieve 100% critical vuln patching within 24h",
                "Build automated threat detection and response",
            ],
        },
        director_id=exec_ids.get("cso"),
    )

    # 8. Product (CPO)
    departments["product"] = await create_department(
        hr_service, company_id,
        name="Product",
        slug="product",
        display_name="Product",
        description="Product management, design, user research, and product strategy. Defines what we build and why.",
        mission="Create products that solve real problems for customers and advance the mission of AI safety and verification.",
        color="#0891b2",
        icon="package",
        sort_order=7,
        max_employees=30,
        required_skills=["product strategy", "user research", "product design", "analytics", "roadmapping", "stakeholder management"],
        budget_usd=2500000.0,
        performance_metrics={
            "feature_adoption_rate": ">= 60%",
            "customer_satisfaction": ">= 4.5/5",
            "time_to_value": "< 7 days",
            "product_led_growth": ">= 30%",
        },
        okrs={
            "objective": "Launch market-leading AI detection products",
            "key_results": [
                "Launch TrustGuard AI v1.0 with 3 detection modalities",
                "Achieve 1000+ paying customers",
                "Net promoter score >= 50",
                "Product-led revenue >= 40% of total",
            ],
        },
        director_id=exec_ids.get("cpo"),
    )

    # 9. Marketing (CMO)
    departments["marketing"] = await create_department(
        hr_service, company_id,
        name="Marketing",
        slug="marketing",
        display_name="Marketing",
        description="Brand, growth marketing, content, developer relations, events, and communications.",
        mission="Build the DEMON GROUP brand as the authority in AI safety and drive sustainable growth across portfolio companies.",
        color="#ec4899",
        icon="megaphone",
        sort_order=8,
        max_employees=20,
        required_skills=["brand strategy", "growth marketing", "content marketing", "developer relations", "events", "PR/communications"],
        budget_usd=1500000.0,
        performance_metrics={
            "CAC_payback_months": "< 12",
            "marketing_sourced_pipeline": ">= 50%",
            "brand_awareness": "top 3 in category",
            "content_engagement_rate": ">= 5%",
        },
        okrs={
            "objective": "Establish DEMON GROUP as the AI safety category leader",
            "key_results": [
                "Achieve 100K+ monthly website visitors",
                "Generate 5000+ MQLs per quarter",
                "Secure 50+ tier-1 media mentions",
                "Build 50K+ developer community",
            ],
        },
        director_id=exec_ids.get("cmo"),
    )

    # 10. Revenue/Sales (CRO)
    departments["revenue"] = await create_department(
        hr_service, company_id,
        name="Revenue",
        slug="revenue",
        display_name="Revenue",
        description="Sales, customer success, partnerships, and revenue operations. Drives top-line growth.",
        mission="Build predictable, scalable revenue engine through consultative sales, customer success, and strategic partnerships.",
        color="#059669",
        icon="trending-up",
        sort_order=9,
        max_employees=25,
        required_skills=["enterprise sales", "customer success", "partnerships", "revenue operations", "negotiation", "account management"],
        budget_usd=2000000.0,
        performance_metrics={
            "ARR_growth": ">= 100% YoY",
            "net_revenue_retention": ">= 120%",
            "sales_cycle_days": "< 90",
            "quota_attainment": ">= 80%",
        },
        okrs={
            "objective": "Build $10M ARR revenue engine",
            "key_results": [
                "Close $3M ARR in Year 1",
                "Achieve 120% NRR",
                "Build partner channel contributing 30% of pipeline",
                "Hire and ramp 10 AEs",
            ],
        },
        director_id=exec_ids.get("cro"),
    )

    # 11. Legal/Compliance
    departments["legal"] = await create_department(
        hr_service, company_id,
        name="Legal & Compliance",
        slug="legal",
        display_name="Legal & Compliance",
        description="Corporate legal, commercial contracts, IP, regulatory compliance, and governance.",
        mission="Enable business velocity while protecting the company through expert legal counsel and proactive compliance.",
        color="#64748b",
        icon="gavel",
        sort_order=10,
        max_employees=10,
        required_skills=["corporate law", "commercial contracts", "IP law", "regulatory compliance", "data privacy", "employment law"],
        budget_usd=800000.0,
        performance_metrics={
            "contract_turnaround_days": "< 5",
            "compliance_incidents": "0",
            "IP_filings": ">= 10/year",
            "litigation_risk": "minimal",
        },
        okrs={
            "objective": "Build world-class legal function enabling rapid growth",
            "key_results": [
                "Implement contract lifecycle management",
                "File 15+ patents for detection technology",
                "Achieve GDPR/CCPA/SOC2 compliance",
                "Reduce external legal spend by 40%",
            ],
        },
        parent_department_id=departments["executive"].id,
    )

    # 12. Research & Development
    departments["rnd"] = await create_department(
        hr_service, company_id,
        name="Research & Development",
        slug="rnd",
        display_name="Research & Development",
        description="Advanced research in AI detection, synthetic media, deepfake technology, and novel verification methods.",
        mission="Push the boundaries of AI detection science through novel research, publications, and breakthrough innovations.",
        color="#7c3aed",
        icon="flask-conical",
        sort_order=11,
        max_employees=20,
        required_skills=["machine learning research", "computer vision", "audio processing", "academic publishing", "experiment design", "reproducible research"],
        budget_usd=2000000.0,
        performance_metrics={
            "papers_published": ">= 5/year at top venues",
            "novel_detections_developed": ">= 3/year",
            "research_to_production_rate": ">= 50%",
            "citation_count": "growing",
        },
        okrs={
            "objective": "Advance the state of the art in synthetic media detection",
            "key_results": [
                "Publish 3 papers at CVPR/ICML/NeurIPS",
                "Develop 2 novel detection architectures",
                "Open source 1 foundational model",
                "Achieve SOTA on 3 benchmarks",
            ],
        },
        parent_department_id=departments["technology"].id,
    )

    # 13. AI Safety & Alignment
    departments["ai_safety"] = await create_department(
        hr_service, company_id,
        name="AI Safety & Alignment",
        slug="ai-safety",
        display_name="AI Safety & Alignment",
        description="AI alignment research, red teaming, safety evaluations, and responsible AI development practices.",
        mission="Ensure all AI systems developed and deployed by DEMON GROUP are safe, aligned, and beneficial.",
        color="#f59e0b",
        icon="brain",
        sort_order=12,
        max_employees=15,
        required_skills=["AI alignment", "red teaming", "safety evaluation", "constitutional AI", "interpretability", "governance"],
        budget_usd=1500000.0,
        performance_metrics={
            "safety_evaluations_completed": "100% of models",
            "red_team_findings": "documented and mitigated",
            "alignment_benchmarks": "passing",
            "incident_response_time": "< 1 hour",
        },
        okrs={
            "objective": "Build industry-leading AI safety practice",
            "key_results": [
                "Implement constitutional AI for all production models",
                "Complete red team assessments for all 5 portfolio models",
                "Publish AI safety framework whitepaper",
                "Achieve zero safety incidents in production",
            ],
        },
        parent_department_id=departments["technology"].id,
    )

    # 14. Special Operations (Bug Bounty)
    departments["special_ops"] = await create_department(
        hr_service, company_id,
        name="Special Operations",
        slug="special-ops",
        display_name="Special Operations",
        description="Bug bounty operations, vulnerability research, penetration testing, and offensive security engagements.",
        mission="Discover and responsibly disclose critical vulnerabilities in high-value targets through elite offensive security operations.",
        color="#be123c",
        icon="target",
        sort_order=13,
        max_employees=30,
        required_skills=["bug bounty hunting", "vulnerability research", "penetration testing", "exploit development", "reverse engineering", "responsible disclosure"],
        budget_usd=3000000.0,
        performance_metrics={
            "critical_findings_per_quarter": ">= 10",
            "bounty_revenue": ">= $500K/quarter",
            "responsible_disclosure_rate": "100%",
            "program_coverage": "top 20 programs",
        },
        okrs={
            "objective": "Build elite bug bounty operation generating $2M+ annually",
            "key_results": [
                "Execute TENCENT-001 operation successfully",
                "Achieve $500K quarterly bounty revenue",
                "Build team of 12 specialized security researchers",
                "Establish partnerships with 5 bug bounty platforms",
            ],
        },
        parent_department_id=departments["security"].id,
    )

    return departments


async def create_executive_team(hr_service: HRService, company_id: UUID, departments: dict) -> dict:
    """Create all 10 C-suite executives."""
    execs = {}

    # 1. CEO - Chief Executive Officer
    execs["ceo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-001",
        full_name="Aisha Al-Farsi",
        email="aisha.alfarsi@demongroup.io",
        preferred_name="Aisha",
        pronouns="she/her",
        job_title="Chief Executive Officer",
        job_description="Founder and CEO of DEMON GROUP. Sets overall strategy, vision, and culture. Final decision authority on all matters. 14-year-old technical founder from Morocco with deep expertise in AI safety and synthetic media detection.",
        hire_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
        department_id=departments["executive"].id,
        role_level="executive",
        authority_level="ceo",
        responsibilities=[
            "Set company vision, mission, and long-term strategy",
            "Make final decisions on all strategic matters",
            "Build and lead the executive team",
            "Manage board relationships and governance",
            "Lead fundraising and investor relations",
            "Define and enforce company culture and values",
            "Approve all major capital allocations",
            "Represent company publicly and in media",
            "Own P&L for entire DEMON GROUP portfolio",
            "Crisis management and reputation protection",
        ],
        skills=[
            {"name": "strategic leadership", "level": "expert", "years_experience": 5, "category": "soft"},
            {"name": "AI safety research", "level": "expert", "years_experience": 4, "category": "technical"},
            {"name": "synthetic media detection", "level": "expert", "years_experience": 4, "category": "technical"},
            {"name": "fundraising", "level": "expert", "years_experience": 3, "category": "domain"},
            {"name": "technical architecture", "level": "advanced", "years_experience": 4, "category": "technical"},
            {"name": "product vision", "level": "expert", "years_experience": 4, "category": "domain"},
            {"name": "team building", "level": "expert", "years_experience": 3, "category": "soft"},
            {"name": "crisis management", "level": "advanced", "years_experience": 2, "category": "soft"},
        ],
        learning_history=[
            {"title": "Y Combinator Startup School", "provider": "Y Combinator", "completed_at": "2023-06-15", "hours": 40},
            {"title": "AI Safety Fundamentals", "provider": "BlueDot Impact", "completed_at": "2023-09-01", "hours": 60},
            {"title": "Corporate Governance for Founders", "provider": "Stanford GSB", "completed_at": "2024-01-20", "hours": 30},
            {"title": "Advanced Negotiation", "provider": "Harvard Law School", "completed_at": "2024-03-10", "hours": 25},
        ],
        certifications=[
            {"name": "AI Safety Fundamentals Certificate", "issuer": "BlueDot Impact", "issued_at": "2023-11-01", "expires_at": None, "credential_id": "AISF-001"},
        ],
        permissions=[
            "company:*", "department:*", "project:*", "employee:*", "finance:*", "strategy:*",
            "board:*", "fundraising:*", "hiring:executive", "release:approve", "release:reject",
        ],
        data_access_level="unrestricted",
        project_access=["*"],
    )

    # 2. COO - Chief Operating Officer
    execs["coo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-002",
        full_name="Marcus Thorne",
        email="marcus.thorne@demongroup.io",
        preferred_name="Marcus",
        pronouns="he/him",
        job_title="Chief Operating Officer",
        job_description="COO responsible for operational excellence, OKR framework, operating cadence, and cross-functional execution. Former VP Operations at a $10B tech company.",
        hire_date=datetime(2024, 1, 15, tzinfo=timezone.utc),
        department_id=departments["operations"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Design and enforce operating cadence (weekly/monthly/quarterly)",
            "Implement and manage OKR framework company-wide",
            "Resolve cross-functional dependencies and blockers",
            "Manage vendor relationships and procurement",
            "Oversee office operations, facilities, and IT",
            "Drive process optimization and efficiency",
            "Coordinate executive communications and meetings",
            "Manage special projects and strategic initiatives",
            "Report operational metrics to CEO and board",
            "Build and lead operations team",
        ],
        skills=[
            {"name": "operations management", "level": "expert", "years_experience": 15, "category": "domain"},
            {"name": "OKR implementation", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "program management", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "process optimization", "level": "expert", "years_experience": 10, "category": "domain"},
            {"name": "vendor management", "level": "advanced", "years_experience": 8, "category": "domain"},
            {"name": "change management", "level": "expert", "years_experience": 10, "category": "soft"},
            {"name": "executive communication", "level": "expert", "years_experience": 12, "category": "soft"},
        ],
        learning_history=[
            {"title": "Executing Strategy", "provider": "Harvard Business School", "completed_at": "2022-06-15", "hours": 60},
            {"title": "Advanced OKR Workshop", "provider": "What Matters", "completed_at": "2023-03-10", "hours": 20},
        ],
        certifications=[
            {"name": "PMP", "issuer": "PMI", "issued_at": "2015-03-15", "expires_at": "2027-03-15", "credential_id": "PMP-123456"},
            {"name": "Six Sigma Black Belt", "issuer": "ASQ", "issued_at": "2018-09-20", "expires_at": None, "credential_id": "SSBB-789012"},
        ],
        permissions=[
            "operations:*", "project:manage", "vendor:manage", "process:configure",
            "meeting:manage", "metrics:read", "metrics:write", "employee:read",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 3. CTO - Chief Technology Officer
    execs["cto"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-003",
        full_name="Dr. Yuki Tanaka",
        email="yuki.tanaka@demongroup.io",
        preferred_name="Yuki",
        pronouns="she/her",
        job_title="Chief Technology Officer",
        job_description="CTO responsible for all technology strategy, engineering, architecture, and technical execution. PhD in Computer Science from MIT, former Distinguished Engineer at Google DeepMind.",
        hire_date=datetime(2024, 1, 15, tzinfo=timezone.utc),
        department_id=departments["technology"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Define and execute technology strategy",
            "Own technical architecture and standards",
            "Lead engineering organization (50+ engineers)",
            "Drive ML/AI research and production deployment",
            "Manage cloud infrastructure and DevOps",
            "Ensure security and compliance in all systems",
            "Evaluate and integrate new technologies",
            "Manage technical debt and refactoring priorities",
            "Build engineering culture and hiring bar",
            "Report technical metrics to CEO and board",
        ],
        skills=[
            {"name": "distributed systems", "level": "expert", "years_experience": 12, "category": "technical"},
            {"name": "ML/AI engineering", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "software architecture", "level": "expert", "years_experience": 12, "category": "technical"},
            {"name": "cloud infrastructure", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "engineering leadership", "level": "expert", "years_experience": 8, "category": "soft"},
            {"name": "technical strategy", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "research management", "level": "advanced", "years_experience": 6, "category": "domain"},
        ],
        learning_history=[
            {"title": "Large Scale ML Systems", "provider": "Stanford", "completed_at": "2022-01-15", "hours": 80},
            {"title": "Engineering Leadership at Scale", "provider": "Google", "completed_at": "2021-06-10", "hours": 40},
        ],
        certifications=[
            {"name": "Google Cloud Professional Architect", "issuer": "Google", "issued_at": "2022-03-15", "expires_at": "2025-03-15", "credential_id": "GCP-PA-345678"},
            {"name": "AWS Solutions Architect Professional", "issuer": "AWS", "issued_at": "2021-09-20", "expires_at": "2024-09-20", "credential_id": "AWS-SAP-901234"},
        ],
        permissions=[
            "technology:*", "engineering:*", "infrastructure:*", "architecture:*",
            "deployment:approve", "tech:strategy", "research:manage", "hiring:engineering",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 4. CFO - Chief Financial Officer
    execs["cfo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-004",
        full_name="Robert Chen",
        email="robert.chen@demongroup.io",
        preferred_name="Robert",
        pronouns="he/him",
        job_title="Chief Financial Officer",
        job_description="CFO responsible for finance, accounting, fundraising, treasury, and investor relations. Former investment banker at Goldman Sachs and CFO of a successful AI startup exit.",
        hire_date=datetime(2024, 2, 1, tzinfo=timezone.utc),
        department_id=departments["finance"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Lead financial planning and analysis (FP&A)",
            "Manage fundraising and investor relations",
            "Oversee accounting, treasury, and tax",
            "Own budgeting and capital allocation process",
            "Manage board financial reporting",
            "Drive unit economics and profitability",
            "Negotiate commercial terms and contracts",
            "Manage audit and compliance requirements",
            "Build financial operations and systems",
            "Advise CEO on strategic financial decisions",
        ],
        skills=[
            {"name": "financial modeling", "level": "expert", "years_experience": 12, "category": "technical"},
            {"name": "fundraising", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "investor relations", "level": "expert", "years_experience": 6, "category": "domain"},
            {"name": "corporate finance", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "M&A", "level": "advanced", "years_experience": 5, "category": "domain"},
            {"name": "FP&A", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "treasury management", "level": "advanced", "years_experience": 6, "category": "technical"},
        ],
        learning_history=[
            {"title": "Strategic CFO Program", "provider": "Wharton", "completed_at": "2023-02-15", "hours": 60},
            {"title": "VC Term Sheet Masterclass", "provider": "YC", "completed_at": "2023-10-20", "hours": 20},
        ],
        certifications=[
            {"name": "CFA Charterholder", "issuer": "CFA Institute", "issued_at": "2016-09-15", "expires_at": None, "credential_id": "CFA-456789"},
            {"name": "CPA", "issuer": "AICPA", "issued_at": "2014-05-30", "expires_at": "2026-05-30", "credential_id": "CPA-012345"},
        ],
        permissions=[
            "finance:*", "accounting:*", "treasury:*", "fundraising:*",
            "investor:*", "budget:approve", "contract:financial", "audit:manage",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 5. CHRO - Chief Human Resources Officer
    execs["chro"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-005",
        full_name="Dr. Amara Okafor",
        email="amara.okafor@demongroup.io",
        preferred_name="Amara",
        pronouns="she/her",
        job_title="Chief Human Resources Officer",
        job_description="CHRO responsible for talent acquisition, people operations, compensation, L&D, culture, and employee experience. PhD in Organizational Psychology, former VP People at Stripe.",
        hire_date=datetime(2024, 2, 1, tzinfo=timezone.utc),
        department_id=departments["hr"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Lead talent acquisition for all roles",
            "Design compensation and benefits programs",
            "Build learning and development framework",
            "Shape company culture and values",
            "Manage employee relations and engagement",
            "Design organizational structure and levels",
            "Oversee performance management system",
            "Drive DEI strategy and initiatives",
            "Manage HR operations and systems",
            "Advise CEO on people strategy",
        ],
        skills=[
            {"name": "talent acquisition", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "compensation design", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "L&D strategy", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "culture building", "level": "expert", "years_experience": 10, "category": "soft"},
            {"name": "org design", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "employee relations", "level": "advanced", "years_experience": 8, "category": "domain"},
            {"name": "DEI leadership", "level": "expert", "years_experience": 6, "category": "domain"},
        ],
        learning_history=[
            {"title": "CHRO Academy", "provider": "HCI", "completed_at": "2022-09-15", "hours": 80},
            {"title": "Executive Coaching Certification", "provider": "ICF", "completed_at": "2021-06-20", "hours": 120},
        ],
        certifications=[
            {"name": "SHRM-SCP", "issuer": "SHRM", "issued_at": "2018-12-15", "expires_at": "2027-12-15", "credential_id": "SHRM-567890"},
            {"name": "SPHR", "issuer": "HRCI", "issued_at": "2017-06-30", "expires_at": "2026-06-30", "credential_id": "SPHR-123456"},
        ],
        permissions=[
            "hr:*", "recruiting:*", "compensation:*", "benefits:*",
            "learning:*", "culture:*", "performance:*", "employee:manage",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 6. CVO - Chief Verification Officer
    execs["cvo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-006",
        full_name="Victor Hayes",
        email="victor.hayes@demongroup.io",
        preferred_name="Victor",
        pronouns="he/him",
        job_title="Chief Verification Officer",
        job_description="CVO responsible for independent verification across all DEMON GROUP projects. Leads the Verification Department with 5 specialists. Deep expertise in security auditing, formal verification, and compliance.",
        hire_date=datetime(2024, 1, 15, tzinfo=timezone.utc),
        department_id=departments["verification"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Lead independent verification function",
            "Define verification standards and methodologies",
            "Approve/reject all production releases",
            "Manage verification team of specialists",
            "Coordinate with projects on verification requirements",
            "Report verification metrics to CEO and board",
            "Own verification tooling and automation",
            "Ensure zero critical vulnerabilities in production",
            "Build verification culture across company",
            "Manage external audit relationships",
        ],
        skills=[
            {"name": "security auditing", "level": "expert", "years_experience": 12, "category": "technical", "certifications": ["OSCP", "OSCE", "CISSP"]},
            {"name": "code review", "level": "expert", "years_experience": 12, "category": "technical"},
            {"name": "penetration testing", "level": "expert", "years_experience": 10, "category": "technical", "certifications": ["OSCP", "OSCE", "GPEN"]},
            {"name": "threat modeling", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "formal verification", "level": "advanced", "years_experience": 5, "category": "technical"},
            {"name": "compliance auditing", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "team leadership", "level": "advanced", "years_experience": 6, "category": "soft"},
        ],
        learning_history=[
            {"title": "Advanced Threat Modeling Workshop", "provider": "SANS", "completed_at": "2024-03-15", "hours": 40},
            {"title": "Cloud Security Architecture", "provider": "AWS Training", "completed_at": "2023-11-20", "hours": 30},
            {"title": "AI/ML Model Security", "provider": "Internal Training", "completed_at": "2024-06-10", "hours": 20},
        ],
        certifications=[
            {"name": "Offensive Security Certified Expert (OSCE)", "issuer": "Offensive Security", "issued_at": "2018-06-15", "expires_at": None, "credential_id": "OSCE-12345"},
            {"name": "Offensive Security Certified Professional (OSCP)", "issuer": "Offensive Security", "issued_at": "2016-03-22", "expires_at": None, "credential_id": "OSCP-67890"},
            {"name": "Certified Information Systems Security Professional (CISSP)", "issuer": "(ISC)²", "issued_at": "2019-01-10", "expires_at": "2027-01-10", "credential_id": "CISSP-11111"},
            {"name": "GIAC Penetration Tester (GPEN)", "issuer": "GIAC", "issued_at": "2017-09-30", "expires_at": "2025-09-30", "credential_id": "GPEN-22222"},
        ],
        permissions=[
            "verification:*", "security:audit", "security:pentest", "code:review",
            "release:approve", "release:reject", "team:manage", "department:configure",
            "compliance:audit", "audit:trail:*",
        ],
        data_access_level="unrestricted",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 7. CSO - Chief Security Officer
    execs["cso"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-007",
        full_name="Elena Rodriguez",
        email="elena.rodriguez@demongroup.io",
        preferred_name="Elena",
        pronouns="she/her",
        job_title="Chief Security Officer",
        job_description="CSO responsible for all security - information security, application security, physical security, and security operations. Former CISO at a Fortune 500 company.",
        hire_date=datetime(2024, 2, 15, tzinfo=timezone.utc),
        department_id=departments["security"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Define and execute security strategy",
            "Lead security organization (25+ people)",
            "Manage incident response and crisis management",
            "Oversee application and cloud security",
            "Manage threat intelligence and red teaming",
            "Ensure regulatory compliance (SOC2, ISO27001)",
            "Manage vendor security assessments",
            "Build security awareness and culture",
            "Report security posture to CEO and board",
            "Own security budget and tooling",
        ],
        skills=[
            {"name": "information security", "level": "expert", "years_experience": 15, "category": "technical"},
            {"name": "application security", "level": "expert", "years_experience": 12, "category": "technical"},
            {"name": "cloud security", "level": "expert", "years_experience": 8, "category": "technical"},
            {"name": "incident response", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "threat intelligence", "level": "advanced", "years_experience": 7, "category": "technical"},
            {"name": "compliance", "level": "expert", "years_experience": 10, "category": "domain"},
            {"name": "security leadership", "level": "expert", "years_experience": 8, "category": "soft"},
        ],
        learning_history=[
            {"title": "CISO Executive Program", "provider": "Carnegie Mellon", "completed_at": "2022-04-15", "hours": 80},
            {"title": "Zero Trust Architecture", "provider": "Microsoft", "completed_at": "2023-08-10", "hours": 30},
        ],
        certifications=[
            {"name": "CISSP", "issuer": "(ISC)²", "issued_at": "2014-03-15", "expires_at": "2026-03-15", "credential_id": "CISSP-789012"},
            {"name": "CISM", "issuer": "ISACA", "issued_at": "2015-09-20", "expires_at": "2027-09-20", "credential_id": "CISM-345678"},
            {"name": "CCSP", "issuer": "(ISC)²", "issued_at": "2020-01-15", "expires_at": "2026-01-15", "credential_id": "CCSP-901234"},
        ],
        permissions=[
            "security:*", "incident:manage", "threat:*", "compliance:*",
            "vendor:security", "redteam:*", "vulnerability:*", "policy:security",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 8. CPO - Chief Product Officer
    execs["cpo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-008",
        full_name="David Park",
        email="david.park@demongroup.io",
        preferred_name="David",
        pronouns="he/him",
        job_title="Chief Product Officer",
        job_description="CPO responsible for product strategy, management, design, and user research. Former VP Product at a leading AI company, built products used by millions.",
        hire_date=datetime(2024, 2, 15, tzinfo=timezone.utc),
        department_id=departments["product"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Define and execute product strategy",
            "Lead product management organization",
            "Own product roadmap and prioritization",
            "Drive user research and customer discovery",
            "Manage product design and UX",
            "Define and track product metrics/KPIs",
            "Coordinate with engineering on delivery",
            "Manage partner and platform integrations",
            "Drive product-led growth strategy",
            "Report product performance to CEO and board",
        ],
        skills=[
            {"name": "product strategy", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "user research", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "product management", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "analytics", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "roadmapping", "level": "expert", "years_experience": 10, "category": "domain"},
            {"name": "stakeholder management", "level": "expert", "years_experience": 10, "category": "soft"},
            {"name": "AI product experience", "level": "advanced", "years_experience": 5, "category": "domain"},
        ],
        learning_history=[
            {"title": "Product Leadership", "provider": "Reforge", "completed_at": "2022-03-15", "hours": 60},
            {"title": "AI Product Management", "provider": "Stanford", "completed_at": "2023-01-20", "hours": 40},
        ],
        certifications=[
            {"name": "Pragmatic Marketing Certified", "issuer": "Pragmatic Institute", "issued_at": "2018-06-15", "expires_at": None, "credential_id": "PMC-456789"},
        ],
        permissions=[
            "product:*", "roadmap:*", "design:*", "research:*",
            "analytics:product", "integration:*", "launch:approve", "pricing:*",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 9. CMO - Chief Marketing Officer
    execs["cmo"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-009",
        full_name="Sofia Andersson",
        email="sofia.andersson@demongroup.io",
        preferred_name="Sofia",
        pronouns="she/her",
        job_title="Chief Marketing Officer",
        job_description="CMO responsible for brand, growth marketing, content, developer relations, events, and communications. Former CMO at a developer tools company that exited for $2B.",
        hire_date=datetime(2024, 3, 1, tzinfo=timezone.utc),
        department_id=departments["marketing"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Define and execute brand strategy",
            "Lead growth marketing and demand generation",
            "Manage content marketing and SEO",
            "Build developer relations and community",
            "Manage events and conference presence",
            "Oversee PR and communications",
            "Drive product marketing and positioning",
            "Manage marketing budget and ROI",
            "Build marketing technology stack",
            "Report marketing metrics to CEO and board",
        ],
        skills=[
            {"name": "brand strategy", "level": "expert", "years_experience": 12, "category": "domain"},
            {"name": "growth marketing", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "developer relations", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "content marketing", "level": "expert", "years_experience": 10, "category": "technical"},
            {"name": "events management", "level": "advanced", "years_experience": 7, "category": "domain"},
            {"name": "PR/communications", "level": "expert", "years_experience": 10, "category": "domain"},
            {"name": "marketing leadership", "level": "expert", "years_experience": 8, "category": "soft"},
        ],
        learning_history=[
            {"title": "CMO Summit", "provider": "Gartner", "completed_at": "2023-05-15", "hours": 30},
            {"title": "Developer Marketing Masterclass", "provider": "Heavybit", "completed_at": "2022-09-20", "hours": 40},
        ],
        certifications=[
            {"name": "Google Analytics Certified", "issuer": "Google", "issued_at": "2022-03-15", "expires_at": "2025-03-15", "credential_id": "GA-789012"},
        ],
        permissions=[
            "marketing:*", "brand:*", "growth:*", "content:*",
            "devrel:*", "events:*", "pr:*", "community:*",
        ],
        data_access_level="standard",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    # 10. CRO - Chief Revenue Officer
    execs["cro"] = await create_executive(
        hr_service, company_id,
        employee_id="DG-EXEC-010",
        full_name="James Mitchell",
        email="james.mitchell@demongroup.io",
        preferred_name="James",
        pronouns="he/him",
        job_title="Chief Revenue Officer",
        job_description="CRO responsible for sales, customer success, partnerships, and revenue operations. Former VP Sales at a cybersecurity company that grew from $10M to $200M ARR.",
        hire_date=datetime(2024, 3, 1, tzinfo=timezone.utc),
        department_id=departments["revenue"].id,
        role_level="executive",
        authority_level="c-suite",
        responsibilities=[
            "Define and execute revenue strategy",
            "Lead sales organization (AEs, SDRs, SEs)",
            "Build and manage customer success",
            "Develop and manage partnerships",
            "Own revenue operations and forecasting",
            "Define sales process and methodology",
            "Manage pipeline generation and conversion",
            "Drive net revenue retention and expansion",
            "Build sales enablement and training",
            "Report revenue metrics to CEO and board",
        ],
        skills=[
            {"name": "enterprise sales", "level": "expert", "years_experience": 15, "category": "domain"},
            {"name": "customer success", "level": "expert", "years_experience": 10, "category": "domain"},
            {"name": "partnerships", "level": "expert", "years_experience": 8, "category": "domain"},
            {"name": "revenue operations", "level": "expert", "years_experience": 8, "category": "technical"},
            {"name": "sales leadership", "level": "expert", "years_experience": 10, "category": "soft"},
            {"name": "negotiation", "level": "expert", "years_experience": 12, "category": "soft"},
            {"name": "forecasting", "level": "expert", "years_experience": 10, "category": "technical"},
        ],
        learning_history=[
            {"title": "CRO Program", "provider": "Revenue Collective", "completed_at": "2022-06-15", "hours": 60},
            {"title": "MEDDICC Sales Methodology", "provider": "MEDDICC Academy", "completed_at": "2021-03-10", "hours": 30},
        ],
        certifications=[
            {"name": "MEDDICC Certified", "issuer": "MEDDICC Academy", "issued_at": "2021-06-15", "expires_at": None, "credential_id": "MEDDICC-123456"},
        ],
        permissions=[
            "revenue:*", "sales:*", "customer_success:*", "partnerships:*",
            "revops:*", "forecasting:*", "pricing:approve", "contract:revenue",
        ],
        data_access_level="elevated",
        project_access=["*"],
        reports_to_id=execs["ceo"].id,
    )

    return execs


async def update_department_directors(hr_service: HRService, departments: dict, execs: dict):
    """Update department directors with executive IDs."""
    director_mapping = {
        "executive": "ceo",
        "operations": "coo",
        "technology": "cto",
        "finance": "cfo",
        "hr": "chro",
        "verification": "cvo",
        "security": "cso",
        "product": "cpo",
        "marketing": "cmo",
        "revenue": "cro",
    }

    for dept_key, exec_key in director_mapping.items():
        if dept_key in departments and exec_key in execs:
            await hr_service.assign_director(departments[dept_key].id, execs[exec_key].id)
            print(f"Assigned {execs[exec_key].full_name} as director of {departments[dept_key].display_name}")


async def setup_reports_to(hr_service: HRService, execs: dict):
    """Set up reporting relationships for executives."""
    # All C-suite reports to CEO (already set in create_executive)
    # Set up VP-level reports
    pass


async def create_projects(hr_service: HRService, company_id: UUID, execs: dict, departments: dict):
    """Create the two initial projects: TrustGuard AI and AI Bug Bounty Company."""
    from app.models.company import Project, ProjectType, ProjectStatus
    from app.services.project_service import ProjectService
    from app.core.database import async_session_maker

    async with async_session_maker() as session:
        project_service = ProjectService(session)

        # Project 1: TrustGuard AI
        trustguard = await project_service.create_project(
            company_id=company_id,
            name="trustguard-ai",
            slug="trustguard-ai",
            display_name="TrustGuard AI",
            project_type=ProjectType.PRODUCT,
            description="AI-powered synthetic media detection platform. Multi-modal detection of deepfakes, synthetic media, and AI-generated content across images, video, audio, and documents.",
            long_description="TrustGuard AI is the flagship product of DEMON GROUP, providing enterprise-grade synthetic media detection through a multi-provider ensemble approach. The platform integrates with 20+ detection providers, offers C2PA verification, evidence chain tracking, and court-ready attestation reports.",
            primary_color="#00d4aa",
            secondary_color="#ffd600",
            icon="shield-check",
            product_url="https://trustguard.ai",
            repository_url="https://github.com/trustguard-ai/platform",
            documentation_url="https://docs.trustguard.ai",
            project_manager_id=execs["cpo"].id,
            executive_sponsor_id=execs["ceo"].id,
            objectives=[
                "Build market-leading synthetic media detection platform",
                "Achieve 99.9% detection accuracy on benchmark datasets",
                "Support 10M+ daily API requests",
                "Integrate 20+ detection providers",
                "Achieve SOC2 Type II compliance",
            ],
            success_metrics={
                "api_requests_per_day": 10000000,
                "detection_accuracy": 0.999,
                "provider_count": 20,
                "customer_count": 1000,
                "arr_usd": 10000000,
            },
            roadmap={
                "Q1_2025": ["Core detection API v1.0", "3 modalities (image, video, audio)", "5 provider integrations"],
                "Q2_2025": ["Document detection", "C2PA verification", "Evidence chain", "10 more providers"],
                "Q3_2025": ["Attestation reports", "Boardroom advisor", "Red team agent", "Enterprise features"],
                "Q4_2025": ["SOC2 Type II", "International expansion", "Partner ecosystem", "Self-serve onboarding"],
            },
            database_schema="trustguard",
            api_namespace="tg",
            permissions_config={
                "roles": ["admin", "analyst", "viewer", "api_user"],
                "default_role": "viewer",
            },
            allowed_roles=["admin", "analyst", "viewer", "api_user"],
            restricted_data_categories=["pii", "evidence", "investigation_data"],
            budget_usd=5000000.0,
            currency="USD",
            start_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
            target_launch_date=datetime(2025, 3, 31, tzinfo=timezone.utc),
        )
        print(f"Created project: {trustguard.display_name} ({trustguard.slug})")

        # Assign key employees to TrustGuard AI
        tg_employees = [
            (execs["cto"].id, "Engineering Lead", ["engineering:lead", "architecture:approve", "deployment:approve"]),
            (execs["cpo"].id, "Product Lead", ["product:lead", "roadmap:approve", "launch:approve"]),
            (execs["cvo"].id, "Verification Lead", ["verification:lead", "release:approve", "release:reject"]),
            (departments["rnd"].director_id if departments["rnd"].director_id else execs["cto"].id, "Research Lead", ["research:lead", "model:approve"]),
        ]
        for emp_id, role, perms in tg_employees:
            try:
                await project_service.add_project_member(
                    project_id=trustguard.id,
                    employee_id=emp_id,
                    project_role=role,
                    project_permissions=perms,
                    allocation_percentage=100,
                )
            except Exception as e:
                print(f"  Note: Could not assign {role}: {e}")

        # Project 2: AI Bug Bounty Company
        bugbounty = await project_service.create_project(
            company_id=company_id,
            name="ai-bug-bounty",
            slug="ai-bug-bounty",
            display_name="AI Bug Bounty Company",
            project_type=ProjectType.PRODUCT,
            description="Elite bug bounty operation focused on AI systems, payment logic, and high-value targets. Executes operations like TENCENT-001 with specialized security researchers.",
            long_description="The AI Bug Bounty Company is DEMON GROUP's offensive security division, executing high-value bug bounty operations against major technology companies. The team specializes in payment logic vulnerabilities, AI/ML system weaknesses, and complex business logic flaws. Current active operation: TENCENT-001 targeting Tencent's payment infrastructure.",
            primary_color="#be123c",
            secondary_color="#f59e0b",
            icon="target",
            product_url="https://bugbounty.demongroup.io",
            repository_url="https://github.com/demon-group/bugbounty-ops",
            documentation_url="https://docs.demongroup.io/bugbounty",
            project_manager_id=execs["cso"].id,
            executive_sponsor_id=execs["ceo"].id,
            objectives=[
                "Execute TENCENT-001 operation successfully",
                "Build team of 12 specialized security researchers",
                "Achieve $500K quarterly bounty revenue",
                "Establish partnerships with 5 bug bounty platforms",
                "Develop proprietary vulnerability discovery tooling",
            ],
            success_metrics={
                "quarterly_bounty_revenue_usd": 500000,
                "critical_findings_per_quarter": 10,
                "team_size": 12,
                "platform_partnerships": 5,
                "tools_developed": 5,
            },
            roadmap={
                "Q1_2025": ["TENCENT-001 reconnaissance", "Team hiring (6 researchers)", "Platform partnerships (2)"],
                "Q2_2025": ["TENCENT-001 exploitation", "Team hiring (12 researchers)", "Platform partnerships (5)"],
                "Q3_2025": ["TENCENT-001 disclosure", "Proprietary tooling v1", "Second operation launch"],
                "Q4_2025": ["$2M ARR", "Third operation", "Tooling v2", "Team of 20"],
            },
            database_schema="bugbounty",
            api_namespace="bb",
            permissions_config={
                "roles": ["operator", "analyst", "lead", "director"],
                "default_role": "analyst",
            },
            allowed_roles=["operator", "analyst", "lead", "director"],
            restricted_data_categories=["vulnerabilities", "exploits", "target_intel", "payout_data"],
            budget_usd=3000000.0,
            currency="USD",
            start_date=datetime(2024, 3, 1, tzinfo=timezone.utc),
            target_launch_date=datetime(2025, 6, 30, tzinfo=timezone.utc),
        )
        print(f"Created project: {bugbounty.display_name} ({bugbounty.slug})")

        # Assign key employees to AI Bug Bounty
        bb_employees = [
            (execs["cso"].id, "Security Lead", ["security:lead", "operation:approve", "disclosure:approve"]),
            (execs["cvo"].id, "Verification Lead", ["verification:lead", "poc:verify", "impact:assess"]),
        ]
        for emp_id, role, perms in bb_employees:
            try:
                await project_service.add_project_member(
                    project_id=bugbounty.id,
                    employee_id=emp_id,
                    project_role=role,
                    project_permissions=perms,
                    allocation_percentage=50,
                )
            except Exception as e:
                print(f"  Note: Could not assign {role}: {e}")

        return {"trustguard_ai": trustguard, "ai_bug_bounty": bugbounty}


async def create_tencent_operation(hr_service: HRService, company_id: UUID, execs: dict, departments: dict):
    """Create the TENCENT-001 operation with 12 specialized security employees."""
    from app.services.project_service import ProjectService
    from app.core.database import async_session_maker
    from app.models.company import Project
    from sqlalchemy import select

    async with async_session_maker() as session:
        project_service = ProjectService(session)

        # Get AI Bug Bounty project
        result = await session.execute(select(Project).where(Project.slug == "ai-bug-bounty"))
        bugbounty = result.scalar_one()

        # Get Special Operations department
        special_ops = departments["special_ops"]

        # Create 12 specialized security employees for TENCENT-001
        tencent_employees = [
            {
                "employee_id": "DG-BB-001",
                "full_name": "Alexandre Dumas",
                "email": "alexandre.dumas@demongroup.io",
                "preferred_name": "Alex",
                "pronouns": "he/him",
                "job_title": "Principal Vulnerability Researcher",
                "job_description": "Leads TENCENT-001 operation. Expert in payment logic vulnerabilities, business logic flaws, and complex multi-step exploits. Former bug bounty hunter with $500K+ lifetime earnings.",
                "hire_date": datetime(2024, 3, 15, tzinfo=timezone.utc),
                "role_level": "principal",
                "authority_level": "lead",
                "responsibilities": [
                    "Lead TENCENT-001 operation end-to-end",
                    "Discover and exploit payment logic vulnerabilities",
                    "Develop novel exploitation techniques",
                    "Mentor junior researchers on the team",
                    "Coordinate with platform on disclosure",
                    "Author high-quality vulnerability reports",
                ],
                "skills": [
                    {"name": "vulnerability research", "level": "expert", "years_experience": 10, "category": "technical"},
                    {"name": "payment logic vulnerabilities", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "business logic flaws", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "bug bounty hunting", "level": "expert", "years_experience": 10, "category": "technical"},
                    {"name": "exploit development", "level": "advanced", "years_experience": 6, "category": "technical"},
                    {"name": "reverse engineering", "level": "advanced", "years_experience": 6, "category": "technical"},
                    {"name": "API security", "level": "expert", "years_experience": 8, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "Advanced Payment Security", "provider": "Internal", "completed_at": "2024-01-15", "hours": 40},
                    {"title": "Tencent Infrastructure Analysis", "provider": "Internal", "completed_at": "2024-03-01", "hours": 60},
                ],
                "certifications": [
                    {"name": "OSCE", "issuer": "Offensive Security", "issued_at": "2020-06-15", "expires_at": None, "credential_id": "OSCE-ABC123"},
                ],
                "permissions": [
                    "operation:lead", "vuln:discover", "exploit:develop", "poc:create",
                    "disclosure:coordinate", "report:author", "team:mentor",
                ],
                "data_access_level": "elevated",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-002",
                "full_name": "Mei Lin",
                "email": "mei.lin@demongroup.io",
                "preferred_name": "Mei",
                "pronouns": "she/her",
                "job_title": "Senior Payment Systems Researcher",
                "job_description": "Specializes in payment infrastructure, financial protocols, and transaction processing systems. Deep knowledge of Tencent's WeChat Pay and Tenpay architectures.",
                "hire_date": datetime(2024, 3, 15, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Analyze Tencent payment infrastructure",
                    "Identify payment logic vulnerabilities",
                    "Test transaction flow edge cases",
                    "Develop payment-specific exploits",
                    "Validate vulnerability impact on financial systems",
                ],
                "skills": [
                    {"name": "payment systems", "level": "expert", "years_experience": 8, "category": "domain"},
                    {"name": "financial protocols", "level": "expert", "years_experience": 7, "category": "domain"},
                    {"name": "transaction processing", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "WeChat Pay architecture", "level": "advanced", "years_experience": 5, "category": "domain"},
                    {"name": "Tenpay internals", "level": "advanced", "years_experience": 5, "category": "domain"},
                    {"name": "PCI DSS", "level": "expert", "years_experience": 6, "category": "domain"},
                ],
                "learning_history": [
                    {"title": "Payment Card Industry Security", "provider": "PCI Council", "completed_at": "2023-06-15", "hours": 40},
                    {"title": "Chinese Payment Systems Deep Dive", "provider": "Internal", "completed_at": "2024-02-01", "hours": 80},
                ],
                "certifications": [
                    {"name": "PCIP", "issuer": "PCI Council", "issued_at": "2022-03-15", "expires_at": "2025-03-15", "credential_id": "PCIP-DEF456"},
                ],
                "permissions": [
                    "vuln:discover", "payment:analyze", "exploit:develop", "impact:assess",
                ],
                "data_access_level": "elevated",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-003",
                "full_name": "Rajesh Kumar",
                "email": "rajesh.kumar@demongroup.io",
                "preferred_name": "Raj",
                "pronouns": "he/him",
                "job_title": "Senior API Security Researcher",
                "job_description": "Expert in API security, GraphQL vulnerabilities, and microservices architectures. Focuses on Tencent's API gateway and microservice mesh.",
                "hire_date": datetime(2024, 3, 20, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Map Tencent API attack surface",
                    "Test GraphQL and REST API vulnerabilities",
                    "Analyze microservice communication",
                    "Discover authorization bypasses",
                    "Develop API-specific exploitation tools",
                ],
                "skills": [
                    {"name": "API security", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "GraphQL security", "level": "expert", "years_experience": 5, "category": "technical"},
                    {"name": "microservices security", "level": "advanced", "years_experience": 6, "category": "technical"},
                    {"name": "authorization bypass", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "rate limiting bypass", "level": "advanced", "years_experience": 5, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "GraphQL Security Masterclass", "provider": "Escape", "completed_at": "2023-09-15", "hours": 30},
                    {"title": "Microservices Security Patterns", "provider": "Internal", "completed_at": "2024-01-20", "hours": 40},
                ],
                "certifications": [
                    {"name": "OSWE", "issuer": "Offensive Security", "issued_at": "2021-12-15", "expires_at": None, "credential_id": "OSWE-GHI789"},
                ],
                "permissions": [
                    "vuln:discover", "api:analyze", "exploit:develop", "tool:create",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-004",
                "full_name": "Sarah Chen",
                "email": "sarah.chen@demongroup.io",
                "preferred_name": "Sarah",
                "pronouns": "she/her",
                "job_title": "Senior Mobile Security Researcher",
                "job_description": "Specializes in iOS and Android application security, reverse engineering mobile apps, and mobile payment vulnerabilities. Targets Tencent's mobile applications.",
                "hire_date": datetime(2024, 3, 20, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Reverse engineer Tencent mobile apps",
                    "Analyze mobile payment implementations",
                    "Discover certificate pinning bypasses",
                    "Test biometric authentication flaws",
                    "Develop mobile exploitation tooling",
                ],
                "skills": [
                    {"name": "iOS security", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "Android security", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "mobile reverse engineering", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "Frida/Objection", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "mobile payment security", "level": "advanced", "years_experience": 5, "category": "domain"},
                ],
                "learning_history": [
                    {"title": "Advanced iOS Reverse Engineering", "provider": "Corellium", "completed_at": "2023-10-15", "hours": 40},
                    {"title": "Android Internals", "provider": "Internal", "completed_at": "2023-11-20", "hours": 50},
                ],
                "certifications": [
                    {"name": "GMOB", "issuer": "GIAC", "issued_at": "2022-06-15", "expires_at": "2026-06-15", "credential_id": "GMOB-JKL012"},
                ],
                "permissions": [
                    "vuln:discover", "mobile:analyze", "reverse:engineer", "exploit:develop",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-005",
                "full_name": "Thomas Anderson",
                "email": "thomas.anderson@demongroup.io",
                "preferred_name": "Tom",
                "pronouns": "he/him",
                "job_title": "Senior Cloud Infrastructure Researcher",
                "job_description": "Expert in cloud security, Kubernetes, and container escape vulnerabilities. Targets Tencent's cloud infrastructure and Kubernetes clusters.",
                "hire_date": datetime(2024, 3, 25, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Map Tencent cloud infrastructure",
                    "Test Kubernetes RBAC misconfigurations",
                    "Discover container escape vulnerabilities",
                    "Analyze cloud IAM policies",
                    "Develop cloud exploitation frameworks",
                ],
                "skills": [
                    {"name": "cloud security", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "Kubernetes security", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "container escape", "level": "advanced", "years_experience": 4, "category": "technical"},
                    {"name": "IAM policy analysis", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "Tencent Cloud", "level": "advanced", "years_experience": 3, "category": "domain"},
                ],
                "learning_history": [
                    {"title": "Kubernetes Security Specialist", "provider": "CNCF", "completed_at": "2023-08-15", "hours": 40},
                    {"title": "Tencent Cloud Security", "provider": "Internal", "completed_at": "2024-02-15", "hours": 60},
                ],
                "certifications": [
                    {"name": "CKS", "issuer": "CNCF", "issued_at": "2022-09-15", "expires_at": "2025-09-15", "credential_id": "CKS-MNO345"},
                    {"name": "AWS Security Specialty", "issuer": "AWS", "issued_at": "2021-12-15", "expires_at": "2024-12-15", "credential_id": "AWS-SEC-PQR678"},
                ],
                "permissions": [
                    "vuln:discover", "cloud:analyze", "k8s:analyze", "exploit:develop",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-006",
                "full_name": "Fatima Al-Zahra",
                "email": "fatima.alzahra@demongroup.io",
                "preferred_name": "Fatima",
                "pronouns": "she/her",
                "job_title": "Senior AI/ML Security Researcher",
                "job_description": "Specializes in adversarial machine learning, model extraction, data poisoning, and AI system vulnerabilities. Targets Tencent's AI services and recommendation systems.",
                "hire_date": datetime(2024, 3, 25, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Test Tencent AI/ML services for vulnerabilities",
                    "Develop adversarial attacks on recommendation systems",
                    "Research model extraction techniques",
                    "Test data poisoning attack vectors",
                    "Analyze AI governance and safety gaps",
                ],
                "skills": [
                    {"name": "adversarial ML", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "model extraction", "level": "expert", "years_experience": 5, "category": "technical"},
                    {"name": "data poisoning", "level": "advanced", "years_experience": 4, "category": "technical"},
                    {"name": "AI safety", "level": "expert", "years_experience": 5, "category": "domain"},
                    {"name": "recommendation systems", "level": "advanced", "years_experience": 4, "category": "domain"},
                ],
                "learning_history": [
                    {"title": "Adversarial ML Workshop", "provider": "NeurIPS", "completed_at": "2023-12-15", "hours": 30},
                    {"title": "AI Safety for Bug Bounty", "provider": "Internal", "completed_at": "2024-01-20", "hours": 40},
                ],
                "certifications": [
                    {"name": "AI Safety Fundamentals", "issuer": "BlueDot Impact", "issued_at": "2023-11-01", "expires_at": None, "credential_id": "AISF-STU901"},
                ],
                "permissions": [
                    "vuln:discover", "ai:test", "adversarial:attack", "model:analyze",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty", "trustguard-ai"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-007",
                "full_name": "Carlos Mendoza",
                "email": "carlos.mendoza@demongroup.io",
                "preferred_name": "Carlos",
                "pronouns": "he/him",
                "job_title": "Senior Web Application Researcher",
                "job_description": "Expert in web application security, client-side vulnerabilities, and complex business logic flaws in web applications. Targets Tencent's web properties.",
                "hire_date": datetime(2024, 4, 1, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Test Tencent web applications for vulnerabilities",
                    "Discover complex business logic flaws",
                    "Analyze client-side security controls",
                    "Test authentication and authorization",
                    "Develop web exploitation tooling",
                ],
                "skills": [
                    {"name": "web application security", "level": "expert", "years_experience": 10, "category": "technical"},
                    {"name": "business logic flaws", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "client-side security", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "authentication bypass", "level": "advanced", "years_experience": 6, "category": "technical"},
                    {"name": "CSP bypass", "level": "advanced", "years_experience": 5, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "Advanced Web App Pentesting", "provider": "PortSwigger", "completed_at": "2023-07-15", "hours": 40},
                    {"title": "Business Logic Flaw Masterclass", "provider": "Internal", "completed_at": "2023-11-10", "hours": 30},
                ],
                "certifications": [
                    {"name": "OSWE", "issuer": "Offensive Security", "issued_at": "2020-03-15", "expires_at": None, "credential_id": "OSWE-VWX234"},
                ],
                "permissions": [
                    "vuln:discover", "web:analyze", "exploit:develop", "bypass:test",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-008",
                "full_name": "Yuki Sato",
                "email": "yuki.sato@demongroup.io",
                "preferred_name": "Yuki",
                "pronouns": "she/her",
                "job_title": "Senior Network & Protocol Researcher",
                "job_description": "Specializes in network protocol vulnerabilities, TLS/SSL weaknesses, and infrastructure-level attacks. Analyzes Tencent's network architecture and custom protocols.",
                "hire_date": datetime(2024, 4, 1, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Analyze Tencent network protocols",
                    "Test custom protocol implementations",
                    "Discover TLS/SSL vulnerabilities",
                    "Research network-level attack vectors",
                    "Develop protocol fuzzing tooling",
                ],
                "skills": [
                    {"name": "network protocols", "level": "expert", "years_experience": 9, "category": "technical"},
                    {"name": "TLS/SSL security", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "protocol fuzzing", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "custom protocol analysis", "level": "advanced", "years_experience": 5, "category": "technical"},
                    {"name": "DDoS mitigation bypass", "level": "advanced", "years_experience": 4, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "Protocol Fuzzing Masterclass", "provider": "Internal", "completed_at": "2023-09-15", "hours": 40},
                    {"title": "TLS 1.3 Deep Dive", "provider": "Real World Crypto", "completed_at": "2023-10-20", "hours": 30},
                ],
                "certifications": [
                    {"name": "GNFA", "issuer": "GIAC", "issued_at": "2021-06-15", "expires_at": "2025-06-15", "credential_id": "GNFA-YZA567"},
                ],
                "permissions": [
                    "vuln:discover", "protocol:analyze", "network:test", "fuzzing:develop",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-009",
                "full_name": "Hassan Al-Rashid",
                "email": "hassan.alrashid@demongroup.io",
                "preferred_name": "Hassan",
                "pronouns": "he/him",
                "job_title": "Senior Supply Chain & Dependency Researcher",
                "job_description": "Specializes in software supply chain attacks, dependency confusion, and third-party component vulnerabilities. Targets Tencent's build pipeline and dependencies.",
                "hire_date": datetime(2024, 4, 5, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Analyze Tencent software supply chain",
                    "Test dependency confusion vulnerabilities",
                    "Research CI/CD pipeline weaknesses",
                    "Discover malicious package vectors",
                    "Develop supply chain monitoring tooling",
                ],
                "skills": [
                    {"name": "supply chain security", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "dependency confusion", "level": "expert", "years_experience": 4, "category": "technical"},
                    {"name": "CI/CD security", "level": "expert", "years_experience": 6, "category": "technical"},
                    {"name": "SBOM analysis", "level": "advanced", "years_experience": 3, "category": "technical"},
                    {"name": "malware analysis", "level": "advanced", "years_experience": 5, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "Software Supply Chain Security", "provider": "OpenSSF", "completed_at": "2023-08-15", "hours": 40},
                    {"title": "Advanced CI/CD Attacks", "provider": "Internal", "completed_at": "2023-12-10", "hours": 30},
                ],
                "certifications": [
                    {"name": "SLSA Practitioner", "issuer": "OpenSSF", "issued_at": "2023-03-15", "expires_at": None, "credential_id": "SLSA-BCD890"},
                ],
                "permissions": [
                    "vuln:discover", "supplychain:analyze", "cicd:test", "dependency:audit",
                ],
                "data_access_level": "standard",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-010",
                "full_name": "Olivia Brown",
                "email": "olivia.brown@demongroup.io",
                "preferred_name": "Olivia",
                "pronouns": "she/her",
                "job_title": "Senior Cryptography Researcher",
                "job_description": "Specializes in cryptographic implementations, side-channel attacks, and protocol vulnerabilities. Analyzes Tencent's cryptographic systems and payment cryptography.",
                "hire_date": datetime(2024, 4, 5, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Analyze Tencent cryptographic implementations",
                    "Test for side-channel vulnerabilities",
                    "Research payment cryptography weaknesses",
                    "Analyze key management systems",
                    "Develop cryptographic attack tooling",
                ],
                "skills": [
                    {"name": "cryptography", "level": "expert", "years_experience": 10, "category": "technical"},
                    {"name": "side-channel attacks", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "payment cryptography", "level": "advanced", "years_experience": 5, "category": "domain"},
                    {"name": "key management", "level": "expert", "years_experience": 8, "category": "technical"},
                    {"name": "protocol verification", "level": "advanced", "years_experience": 5, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "Applied Cryptography", "provider": "Stanford", "completed_at": "2022-06-15", "hours": 80},
                    {"title": "Side-Channel Analysis", "provider": "CHES", "completed_at": "2023-09-15", "hours": 40},
                ],
                "certifications": [
                    {"name": "GCPM", "issuer": "GIAC", "issued_at": "2021-12-15", "expires_at": "2025-12-15", "credential_id": "GCPM-EFG123"},
                ],
                "permissions": [
                    "vuln:discover", "crypto:analyze", "sidechannel:test", "keymgmt:audit",
                ],
                "data_access_level": "elevated",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-011",
                "full_name": "Priya Natarajan",
                "email": "priya.natarajan@demongroup.io",
                "preferred_name": "Priya",
                "pronouns": "she/her",
                "job_title": "Senior Vulnerability Verification Specialist",
                "job_description": "Verification specialist embedded in the bug bounty team. Independently verifies all discovered vulnerabilities, creates reproduction PoCs, and assesses true impact before disclosure.",
                "hire_date": datetime(2024, 4, 10, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Independently verify all discovered vulnerabilities",
                    "Create reliable reproduction PoCs",
                    "Assess true business impact of findings",
                    "Validate exploit reliability",
                    "Coordinate with Verification Department on standards",
                    "Ensure disclosure quality meets platform requirements",
                ],
                "skills": [
                    {"name": "vulnerability verification", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "PoC development", "level": "expert", "years_experience": 7, "category": "technical"},
                    {"name": "impact assessment", "level": "expert", "years_experience": 6, "category": "domain"},
                    {"name": "exploit reliability testing", "level": "advanced", "years_experience": 5, "category": "technical"},
                    {"name": "bug bounty platforms", "level": "expert", "years_experience": 5, "category": "domain"},
                ],
                "learning_history": [
                    {"title": "Vulnerability Verification Standards", "provider": "Internal", "completed_at": "2024-01-15", "hours": 30},
                    {"title": "Platform Disclosure Requirements", "provider": "HackerOne", "completed_at": "2023-11-20", "hours": 20},
                ],
                "certifications": [
                    {"name": "OSCP", "issuer": "Offensive Security", "issued_at": "2021-06-15", "expires_at": None, "credential_id": "OSCP-HIJ456"},
                ],
                "permissions": [
                    "verification:verify", "poc:create", "impact:assess", "disclosure:review",
                    "quality:ensure", "standard:enforce",
                ],
                "data_access_level": "elevated",
                "project_access": ["ai-bug-bounty"],
                "is_ai_agent": False,
            },
            {
                "employee_id": "DG-BB-012",
                "full_name": "James Morrison",
                "email": "james.morrison@demongroup.io",
                "preferred_name": "James",
                "pronouns": "he/him",
                "job_title": "AI Agent Verification Specialist",
                "job_description": "Specializes in LLM output verification, prompt injection testing, and AI safety validation. Verifies AI-assisted vulnerability discovery and ensures AI tools don't introduce false positives.",
                "hire_date": datetime(2024, 4, 1, tzinfo=timezone.utc),
                "role_level": "senior",
                "authority_level": "senior",
                "responsibilities": [
                    "Verify AI-assisted vulnerability discovery",
                    "Test for prompt injection in AI tools",
                    "Validate LLM-generated exploit code",
                    "Ensure AI safety in automated tooling",
                    "Develop AI verification frameworks",
                    "Red team AI-assisted research tools",
                ],
                "skills": [
                    {"name": "LLM evaluation", "level": "expert", "years_experience": 4, "category": "technical"},
                    {"name": "prompt injection testing", "level": "expert", "years_experience": 3, "category": "technical"},
                    {"name": "AI safety", "level": "expert", "years_experience": 4, "category": "domain"},
                    {"name": "red teaming", "level": "expert", "years_experience": 5, "category": "technical"},
                    {"name": "RAG verification", "level": "expert", "years_experience": 2, "category": "technical"},
                ],
                "learning_history": [
                    {"title": "AI Red Teaming Certification", "provider": "MITRE / NIST", "completed_at": "2024-02-15", "hours": 40},
                    {"title": "LLM Security Practitioner", "provider": "OWASP", "completed_at": "2024-05-20", "hours": 30},
                ],
                "certifications": [
                    {"name": "CRTO", "issuer": "Zero Point Security", "issued_at": "2022-07-15", "expires_at": None, "credential_id": "CRTO-KLM789"},
                    {"name": "LLM Security Practitioner", "issuer": "OWASP", "issued_at": "2024-05-20", "expires_at": "2026-05-20", "credential_id": "OWASP-LLM-OPQ012"},
                ],
                "permissions": [
                    "ai:verify", "ai:redteam", "prompt:test", "model:test",
                    "rag:verify", "tool:validate",
                ],
                "data_access_level": "elevated",
                "project_access": ["ai-bug-bounty", "trustguard-ai"],
                "is_ai_agent": False,
            },
        ]

        created_count = 0
        for emp_data in tencent_employees:
            try:
                employee = await hr_service.create_employee(
                    company_id=company_id,
                    employee_id=emp_data["employee_id"],
                    full_name=emp_data["full_name"],
                    email=emp_data["email"],
                    preferred_name=emp_data["preferred_name"],
                    pronouns=emp_data["pronouns"],
                    job_title=emp_data["job_title"],
                    job_description=emp_data["job_description"],
                    hire_date=emp_data["hire_date"],
                    department_id=special_ops.id,
                    employment_type=EmploymentType.FULL_TIME,
                    role_level=emp_data["role_level"],
                    authority_level=emp_data["authority_level"],
                    responsibilities=emp_data["responsibilities"],
                    skills=emp_data["skills"],
                    learning_history=emp_data["learning_history"],
                    certifications=emp_data["certifications"],
                    permissions=emp_data["permissions"],
                    denied_permissions=[],
                    data_access_level=emp_data["data_access_level"],
                    project_access=emp_data["project_access"],
                    is_ai_agent=emp_data["is_ai_agent"],
                    reports_to_id=execs["cso"].id,  # All report to CSO
                )
                print(f"Created TENCENT-001 team member: {employee.full_name} ({employee.employee_id})")
                created_count += 1

                # Assign to AI Bug Bounty project
                await project_service.add_project_member(
                    project_id=bugbounty.id,
                    employee_id=employee.id,
                    project_role="Security Researcher",
                    project_permissions=emp_data["permissions"],
                    allocation_percentage=100,
                )
            except ValueError as e:
                if "already exists" in str(e):
                    print(f"Employee {emp_data['employee_id']} already exists, skipping")
                else:
                    raise

        print(f"\nCreated {created_count} TENCENT-001 team members")

        # Create TENCENT-001 milestone
        from app.models.company import ProjectMilestone
        milestone = await project_service.create_milestone(
            project_id=bugbounty.id,
            name="TENCENT-001 Operation Complete",
            target_date=datetime(2025, 6, 30, tzinfo=timezone.utc),
            description="Complete TENCENT-001 operation: reconnaissance, vulnerability discovery, exploitation, verification, and responsible disclosure to Tencent via YesWeHack.",
            success_criteria=[
                "Complete reconnaissance of Tencent payment infrastructure",
                "Discover minimum 4 critical payment logic vulnerabilities",
                "Develop working PoCs for all findings",
                "Independent verification by Priya Natarajan (DG-BB-011)",
                "AI-assisted findings verified by James Morrison (DG-BB-012)",
                "Responsible disclosure via YesWeHack platform",
                "Achieve minimum $50K in bounty rewards",
            ],
        )
        print(f"Created milestone: {milestone.name}")


async def main():
    """Main function to create executive team, departments, projects, and TENCENT-001 operation."""
    print("=" * 70)
    print("Creating DEMON GROUP Executive Team, Departments & Projects")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)

        # Get DEMON GROUP company
        company = await get_demon_group_company(hr_service)
        company_id = company.id

        print(f"\nCompany: {company.name} ({company.slug})")
        print(f"Company ID: {company_id}")

        # Create all 14 departments (Verification already exists)
        print("\n" + "=" * 70)
        print("Creating 14 Departments...")
        print("=" * 70)
        departments = await create_all_departments(hr_service, company_id, {})

        # Create executive team
        print("\n" + "=" * 70)
        print("Creating 10 C-Suite Executives...")
        print("=" * 70)
        execs = await create_executive_team(hr_service, company_id, departments)

        # Update department directors
        print("\n" + "=" * 70)
        print("Assigning Department Directors...")
        print("=" * 70)
        await update_department_directors(hr_service, departments, execs)

        # Create projects
        print("\n" + "=" * 70)
        print("Creating Projects: TrustGuard AI & AI Bug Bounty Company...")
        print("=" * 70)
        projects = await create_projects(hr_service, company_id, execs, departments)

        # Create TENCENT-001 operation team
        print("\n" + "=" * 70)
        print("Creating TENCENT-001 Operation Team (12 Specialized Researchers)...")
        print("=" * 70)
        await create_tencent_operation(hr_service, company_id, execs, departments)

        print("\n" + "=" * 70)
        print("SUMMARY")
        print("=" * 70)
        print(f"Company: {company.name}")
        print(f"\nDepartments ({len(departments)}):")
        for key, dept in departments.items():
            director = "TBD"
            for exec_key, exec_emp in execs.items():
                if exec_emp.id == dept.director_id:
                    director = f"{exec_emp.full_name} ({exec_key.upper()})"
                    break
            print(f"  {dept.sort_order:2d}. {dept.display_name} ({dept.slug}) - Director: {director}")

        print(f"\nExecutives ({len(execs)}):")
        for key, exec_emp in execs.items():
            print(f"  {exec_emp.employee_id}: {exec_emp.full_name} - {exec_emp.job_title}")

        print(f"\nProjects ({len(projects)}):")
        for key, proj in projects.items():
            print(f"  {proj.display_name} ({proj.slug}) - Budget: ${proj.budget_usd:,.0f}")

        print("\n✅ DEMON GROUP executive structure created successfully!")


if __name__ == "__main__":
    asyncio.run(main())