#!/usr/bin/env python3
"""
Script to set up Verification Department workflows:
1. Create verification tasks for existing project tasks
2. Set up evidence collection templates
3. Configure second-verifier workflows for high-risk items
4. Create sample verification tasks for TENCENT-001 operation
"""

import asyncio
from datetime import datetime, timezone, timedelta
from uuid import UUID, uuid4

from sqlalchemy import select

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    CompanyDepartment,
    Employee,
    Project,
    ProjectTask,
    ProjectMilestone,
    VerificationTask,
    VerificationStatus,
    VerificationRiskLevel,
    ProjectStatus,
    ProjectType,
)
from app.services.verification_service import VerificationService
from app.services.project_service import ProjectService
from app.services.hr_service import HRService


async def get_demon_group_company(hr_service: HRService) -> Company:
    """Get DEMON GROUP company."""
    company = await hr_service.get_company_by_slug("demon-group")
    if not company:
        raise ValueError("DEMON GROUP company not found")
    return company


async def get_projects(project_service: ProjectService, company_id: UUID) -> list[Project]:
    """Get all projects."""
    return await project_service.list_projects(company_id)


async def get_project_tasks(project_service: ProjectService, project_id: UUID) -> list[ProjectTask]:
    """Get all tasks for a project."""
    return await project_service.list_tasks(project_id)


async def get_verification_employees(hr_service: HRService, company_id: UUID) -> list[Employee]:
    """Get verification department employees."""
    depts = await hr_service.get_department_tree(company_id)
    dept = next((d for d in depts if d.slug == "verification"), None)
    if not dept:
        raise ValueError("Verification department not found")
    return await hr_service.list_employees(company_id, department_id=dept.id, limit=20)


async def get_security_employees(hr_service: HRService, company_id: UUID) -> list[Employee]:
    """Get security/special-ops employees."""
    depts = await hr_service.get_department_tree(company_id)
    dept = next((d for d in depts if d.slug == "special-ops"), None)
    if not dept:
        return []
    return await hr_service.list_employees(company_id, department_id=dept.id, limit=20)


async def create_verification_tasks_from_project_tasks(
    verification_service: VerificationService,
    project_service: ProjectService,
    hr_service: HRService,
    project: Project,
    verifiers: list[Employee],
) -> int:
    """Create verification tasks for project tasks that need verification."""
    created = 0

    tasks = await get_project_tasks(project_service, project.id)

    # Filter tasks that need verification (not verified yet)
    tasks_needing_verification = [
        t for t in tasks
        if t.verification_status in [VerificationStatus.AWAITING_VERIFICATION, VerificationStatus.UNDER_REVIEW]
    ]

    if not tasks_needing_verification:
        print(f"  No tasks needing verification in project {project.slug}")
        return 0

    # Assign verifiers based on role and risk
    lead_verifier = next((v for v in verifiers if "Lead" in v.job_title), verifiers[0] if verifiers else None)
    senior_verifiers = [v for v in verifiers if "Senior" in v.job_title or "Specialist" in v.job_title]
    all_verifiers = verifiers

    for task in tasks_needing_verification:
        # Determine verifier based on risk level
        if task.verification_risk_level in [VerificationRiskLevel.HIGH, VerificationRiskLevel.CRITICAL]:
            verifier = lead_verifier or (senior_verifiers[0] if senior_verifiers else all_verifiers[0])
            requires_second = True
            second_verifier = senior_verifiers[0] if senior_verifiers else (all_verifiers[1] if len(all_verifiers) > 1 else None)
        else:
            verifier = senior_verifiers[0] if senior_verifiers else (all_verifiers[0] if all_verifiers else None)
            requires_second = task.verification_risk_level == VerificationRiskLevel.MEDIUM
            second_verifier = senior_verifiers[1] if len(senior_verifiers) > 1 else (all_verifiers[1] if len(all_verifiers) > 1 else None)

        if not verifier:
            print(f"  No verifier available for task {task.title}")
            continue

        try:
            verification = await verification_service.create_verification_from_project_task(
                project_task_id=task.id,
                verifier_id=verifier.id,
                assigned_by_id=lead_verifier.id if lead_verifier else verifier.id,
                requires_second_verifier=requires_second,
                second_verifier_id=second_verifier.id if second_verifier else None,
            )
            created += 1
            print(f"  Created verification task: {verification.title} (verifier: {verifier.full_name}, 2nd: {second_verifier.full_name if second_verifier else 'N/A'})")
        except ValueError as e:
            print(f"  Skipped task {task.title}: {e}")

    return created


async def create_tencent_operation_verifications(
    verification_service: VerificationService,
    project_service: ProjectService,
    hr_service: HRService,
    project: Project,
    verifiers: list[Employee],
    security_researchers: list[Employee],
) -> int:
    """Create verification tasks specific to TENCENT-001 operation."""
    created = 0

    # Get TENCENT-001 milestone
    milestones = await project_service.list_milestones(project.id)
    tencent_milestone = next((m for m in milestones if "TENCENT" in m.name.upper()), None)

    if not tencent_milestone:
        print("  TENCENT-001 milestone not found")
        return 0

    # Get all tasks for this project
    tasks = await project_service.list_tasks(project.id)

    # Map researchers to their specializations
    researcher_map = {}
    for r in security_researchers:
        if "Payment" in r.job_title:
            researcher_map["payment"] = r
        elif "API" in r.job_title:
            researcher_map["api"] = r
        elif "Mobile" in r.job_title:
            researcher_map["mobile"] = r
        elif "Cloud" in r.job_title:
            researcher_map["cloud"] = r
        elif "AI/ML" in r.job_title:
            researcher_map["ai"] = r
        elif "Web" in r.job_title:
            researcher_map["web"] = r
        elif "Network" in r.job_title:
            researcher_map["network"] = r
        elif "Supply" in r.job_title:
            researcher_map["supply"] = r
        elif "Cryptography" in r.job_title:
            researcher_map["crypto"] = r
        elif "Verification" in r.job_title:
            researcher_map["verification"] = r

    lead_verifier = next((v for v in verifiers if "Lead" in v.job_title), verifiers[0] if verifiers else None)
    cvo = next((v for v in verifiers if "Chief Verification" in v.job_title), None)

    # Create high-risk verification tasks for each research area
    verification_templates = [
        {
            "title": "TENCENT-001: Payment Logic Vulnerability Verification",
            "description": "Independent verification of payment system vulnerability findings against Tencent platforms",
            "risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Reproducible PoC for each finding",
                "Business impact assessment with evidence",
                "CVSS scoring with justification",
                "Disclosure timeline compliance",
            ],
            "verifier_role": "payment",
        },
        {
            "title": "TENCENT-001: API Security Authorization Bypass Verification",
            "description": "Verify API authorization bypass vulnerabilities (BOLA/IDOR) in Tencent APIs",
            "risk_level": VerificationRiskLevel.HIGH,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Authenticated vs unauthenticated test cases",
                "Scope boundary verification",
                "Rate limiting bypass evidence",
            ],
            "verifier_role": "api",
        },
        {
            "title": "TENCENT-001: Mobile App Security Verification",
            "description": "Verify mobile application vulnerabilities including binary analysis findings",
            "risk_level": VerificationRiskLevel.HIGH,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Static analysis evidence",
                "Dynamic analysis reproduction",
                "Certificate pinning bypass proof",
            ],
            "verifier_role": "mobile",
        },
        {
            "title": "TENCENT-001: Cloud Infrastructure Vulnerability Verification",
            "description": "Verify cloud misconfiguration and infrastructure vulnerabilities",
            "risk_level": VerificationRiskLevel.HIGH,
            "requires_second": False,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Infrastructure as Code scan results",
                "Privilege escalation proof",
                "Data exposure evidence",
            ],
            "verifier_role": "cloud",
        },
        {
            "title": "TENCENT-001: AI/ML Model Security Verification",
            "description": "Verify adversarial ML and model extraction vulnerabilities",
            "risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Adversarial example generation proof",
                "Model extraction accuracy metrics",
                "Membership inference attack results",
            ],
            "verifier_role": "ai",
        },
        {
            "title": "TENCENT-001: Web Application Security Verification",
            "description": "Verify web application vulnerabilities (XSS, CSRF, SSRF, etc.)",
            "risk_level": VerificationRiskLevel.HIGH,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Browser-reproducible PoC",
                "WAF bypass documentation",
                "Session management flaws",
            ],
            "verifier_role": "web",
        },
        {
            "title": "TENCENT-001: Network & Protocol Analysis Verification",
            "description": "Verify network-level vulnerabilities and protocol weaknesses",
            "risk_level": VerificationRiskLevel.MEDIUM,
            "requires_second": False,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "PCAP evidence",
                "Protocol fuzzing results",
                "MITM reproduction",
            ],
            "verifier_role": "network",
        },
        {
            "title": "TENCENT-001: Supply Chain & Dependency Verification",
            "description": "Verify supply chain and third-party dependency vulnerabilities",
            "risk_level": VerificationRiskLevel.HIGH,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "SBOM analysis",
                "Dependency confusion proof",
                "Malicious package evidence",
            ],
            "verifier_role": "supply",
        },
        {
            "title": "TENCENT-001: Cryptographic Implementation Verification",
            "description": "Verify cryptographic weaknesses and implementation flaws",
            "risk_level": VerificationRiskLevel.CRITICAL,
            "requires_second": True,
            "source_type": "bug_bounty_finding",
            "requirements": [
                "Side-channel analysis results",
                "Weak randomness evidence",
                "Protocol downgrade proof",
            ],
            "verifier_role": "crypto",
        },
    ]

    for template in verification_templates:
        # Get appropriate verifier
        researcher = researcher_map.get(template["verifier_role"])
        verifier = researcher if researcher else (verifiers[1] if len(verifiers) > 1 else verifiers[0])
        second_verifier = cvo if template["requires_second"] else None

        # Create a mock project task to link to (since these are bug bounty findings)
        mock_task = ProjectTask(
            id=uuid4(),
            project_id=project.id,
            title=template["title"].replace("TENCENT-001: ", "").replace(" Verification", ""),
            description=template["description"],
            objective=f"Verify {template['title']}",
            acceptance_criteria=template["requirements"],
            task_type="verification",
            priority="high" if template["risk_level"] in [VerificationRiskLevel.HIGH, VerificationRiskLevel.CRITICAL] else "normal",
            status="done",
            verification_status=VerificationStatus.AWAITING_VERIFICATION,
            verification_risk_level=template["risk_level"],
            assigned_to_id=verifier.id,
            assigned_by_id=cvo.id if cvo else lead_verifier.id if lead_verifier else verifier.id,
        )

        # Actually create the project task first
        verification_service.db.add(mock_task)
        await verification_service.db.commit()
        await verification_service.db.refresh(mock_task)

        try:
            verification = await verification_service.create_verification_from_project_task(
                project_task_id=mock_task.id,
                verifier_id=verifier.id,
                assigned_by_id=cvo.id if cvo else lead_verifier.id if lead_verifier else verifier.id,
                requires_second_verifier=template["requires_second"],
                second_verifier_id=second_verifier.id if second_verifier else None,
            )
            created += 1
            print(f"  Created TENCENT verification: {verification.title}")
            print(f"    Primary: {verifier.full_name} ({verifier.job_title})")
            print(f"    Second: {second_verifier.full_name if second_verifier else 'N/A'}")
        except ValueError as e:
            print(f"  Skipped: {e}")

    return created


async def setup_verification_evidence_templates() -> dict:
    """Define evidence collection templates for different verification types."""
    return {
        "code_review": {
            "name": "Code Review Verification",
            "required_evidence": [
                "Files inspected (paths)",
                "Static analysis tool output",
                "Security findings with line numbers",
                "Architecture decision records reviewed",
                "Test coverage report",
            ],
            "optional_evidence": [
                "Dependency scan results",
                "License compliance check",
                "Performance benchmark results",
            ],
        },
        "bug_bounty_finding": {
            "name": "Bug Bounty Finding Verification",
            "required_evidence": [
                "Reproducible Proof of Concept (PoC)",
                "Step-by-step reproduction guide",
                "Impact assessment with evidence",
                "CVSS v3.1 score with vector",
                "Scope confirmation (in-scope asset)",
                "Disclosure timeline documentation",
            ],
            "optional_evidence": [
                "Video demonstration",
                "Network traffic capture (PCAP)",
                "Screenshots of vulnerable behavior",
                "Triager communication logs",
            ],
        },
        "deployment": {
            "name": "Deployment Verification",
            "required_evidence": [
                "CI/CD pipeline logs",
                "Health check results",
                "Rollback test confirmation",
                "Infrastructure as Code validation",
                "Security scan results (container, IaC)",
            ],
            "optional_evidence": [
                "Load test results",
                "Canary deployment metrics",
                "Database migration verification",
            ],
        },
        "security_assessment": {
            "name": "Security Assessment Verification",
            "required_evidence": [
                "Threat model review",
                "Attack surface mapping",
                "Vulnerability scan results",
                "Penetration test findings",
                "Remediation verification",
            ],
            "optional_evidence": [
                "Red team exercise results",
                "Compliance checklists",
                "Third-party audit reports",
            ],
        },
        "ai_model": {
            "name": "AI Model Verification",
            "required_evidence": [
                "Model card documentation",
                "Evaluation benchmark results",
                "Bias and fairness assessment",
                "Adversarial robustness testing",
                "Data provenance verification",
                "C2PA manifest validation",
            ],
            "optional_evidence": [
                "Interpretability analysis",
                "Red team assessment report",
                "Drift monitoring setup",
                "A/B test results",
            ],
        },
    }


async def create_sample_verification_evidence(
    verification_service: VerificationService,
    verifiers: list[Employee],
) -> int:
    """Add sample evidence to existing verification tasks."""
    created = 0

    # Get all verification tasks
    company = await get_demon_group_company(HRService(verification_service.db))
    tasks = await verification_service.list_verification_tasks(company.id, limit=50)

    lead_verifier = next((v for v in verifiers if "Lead" in v.job_title), verifiers[0] if verifiers else None)

    for task in tasks:
        if task.status == VerificationStatus.UNDER_REVIEW and task.verifier_id:
            verifier = next((v for v in verifiers if v.id == task.verifier_id), lead_verifier)
            if not verifier:
                continue

            # Add evidence based on risk level
            if task.risk_level in [VerificationRiskLevel.HIGH, VerificationRiskLevel.CRITICAL]:
                evidence = {
                    "files_inspected": [
                        f"src/{task.source_type.replace('_', '/')}/main.py",
                        f"tests/{task.source_type.replace('_', '/')}/test_main.py",
                        "config/security.yaml",
                    ],
                    "tests_executed": [
                        {"name": "unit_tests", "passed": True, "duration_ms": 1250},
                        {"name": "integration_tests", "passed": True, "duration_ms": 3400},
                        {"name": "security_scan", "passed": True, "duration_ms": 5600},
                        {"name": "penetration_test", "passed": True, "duration_ms": 120000},
                    ],
                    "test_results": {
                        "coverage": 94.5,
                        "security_findings": 0,
                        "critical_vulns": 0,
                        "high_vulns": 0,
                    },
                    "screenshots": [
                        "evidence/scan_results.png",
                        "evidence/poc_demo.png",
                    ],
                    "logs": [
                        "verification/verification_log.txt",
                        "verification/poc_execution.log",
                    ],
                    "security_findings": [
                        {"type": "info", "description": "All security checks passed", "severity": "info"},
                    ],
                }
            else:
                evidence = {
                    "files_inspected": [
                        f"src/{task.source_type.replace('_', '/')}/main.py",
                    ],
                    "tests_executed": [
                        {"name": "unit_tests", "passed": True, "duration_ms": 850},
                    ],
                    "test_results": {
                        "coverage": 87.2,
                    },
                    "logs": [
                        "verification/verification_log.txt",
                    ],
                }

            try:
                await verification_service.add_verification_evidence(
                    verification_id=task.id,
                    verifier_id=verifier.id,
                    **evidence,
                )
                created += 1
            except ValueError:
                pass

    return created


async def make_sample_verification_decisions(
    verification_service: VerificationService,
    verifiers: list[Employee],
) -> int:
    """Make sample verification decisions for tasks with evidence."""
    decided = 0

    company = await get_demon_group_company(HRService(verification_service.db))
    tasks = await verification_service.list_verification_tasks(company.id, limit=50)

    lead_verifier = next((v for v in verifiers if "Lead" in v.job_title), verifiers[0] if verifiers else None)
    cvo = next((v for v in verifiers if "Chief Verification" in v.job_title), None)

    for task in tasks:
        if task.status == VerificationStatus.UNDER_REVIEW and task.verifier_id:
            verifier = next((v for v in verifiers if v.id == task.verifier_id), lead_verifier)
            if not verifier:
                continue

            # Simulate decision based on risk level
            if task.risk_level == VerificationRiskLevel.CRITICAL:
                decision = "needs_changes"
                notes = "Critical findings require additional evidence and second verifier review"
                problems = [
                    "Need additional PoC for edge case",
                    "Impact assessment needs quantification",
                    "Disclosure timeline must be confirmed",
                ]
            elif task.risk_level == VerificationRiskLevel.HIGH:
                decision = "passed"
                notes = "All verification criteria met. Findings validated and reproducible."
                problems = []
            else:
                decision = "passed"
                notes = "Standard verification passed. No critical issues found."
                problems = []

            try:
                if task.requires_second_verifier and task.second_verifier_id:
                    # First verifier makes initial decision
                    await verification_service.make_verification_decision(
                        verification_id=task.id,
                        verifier_id=verifier.id,
                        decision=decision,
                        notes=notes,
                        remaining_problems=problems,
                    )

                    # Second verifier makes final decision
                    if cvo:
                        await verification_service.make_final_verification_decision(
                            verification_id=task.id,
                            verifier_id=cvo.id,
                            final_decision="approved_for_release" if decision == "passed" else "needs_changes",
                            approved_for_release=decision == "passed",
                            notes=f"Second verifier review: {notes}",
                        )
                else:
                    # Single verifier decision
                    await verification_service.make_verification_decision(
                        verification_id=task.id,
                        verifier_id=verifier.id,
                        decision=decision,
                        notes=notes,
                        remaining_problems=problems,
                    )
                decided += 1
            except ValueError as e:
                print(f"  Decision failed for {task.title}: {e}")

    return decided


async def main():
    """Main function to set up verification workflows."""
    print("=" * 70)
    print("Setting Up DEMON GROUP Verification Department Workflows")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)
        verification_service = VerificationService(session)
        project_service = ProjectService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        # Get verification employees
        verifiers = await get_verification_employees(hr_service, company_id)
        print(f"Verification employees: {len(verifiers)}")
        for v in verifiers:
            print(f"  {v.employee_id} - {v.full_name} - {v.job_title}")

        # Get security researchers
        security_researchers = await get_security_employees(hr_service, company_id)
        print(f"\nSecurity researchers: {len(security_researchers)}")
        for r in security_researchers:
            print(f"  {r.employee_id} - {r.full_name} - {r.job_title}")

        # Get projects
        projects = await get_projects(project_service, company_id)
        print(f"\nProjects: {len(projects)}")
        for p in projects:
            print(f"  {p.slug} - {p.display_name} ({p.status.value})")

        total_created = 0

        # 1. Create verification tasks from existing project tasks
        print("\n" + "=" * 70)
        print("Creating Verification Tasks from Project Tasks...")
        print("=" * 70)
        for project in projects:
            print(f"\nProject: {project.slug}")
            created = await create_verification_tasks_from_project_tasks(
                verification_service, project_service, hr_service, project, verifiers
            )
            total_created += created
            print(f"  Created {created} verification tasks")

        # 2. Create TENCENT-001 specific verifications
        print("\n" + "=" * 70)
        print("Creating TENCENT-001 Operation Verifications...")
        print("=" * 70)
        tencent_project = next((p for p in projects if p.slug == "ai-bug-bounty"), None)
        if tencent_project:
            created = await create_tencent_operation_verifications(
                verification_service, project_service, hr_service,
                tencent_project, verifiers, security_researchers
            )
            total_created += created
            print(f"  Created {created} TENCENT verification tasks")

        # 3. Set up evidence templates
        print("\n" + "=" * 70)
        print("Setting Up Evidence Collection Templates...")
        print("=" * 70)
        templates = await setup_verification_evidence_templates()
        for key, template in templates.items():
            print(f"  {template['name']}: {len(template['required_evidence'])} required, {len(template['optional_evidence'])} optional")

        # 4. Add sample evidence
        print("\n" + "=" * 70)
        print("Adding Sample Verification Evidence...")
        print("=" * 70)
        created = await create_sample_verification_evidence(verification_service, verifiers)
        print(f"  Added evidence to {created} verification tasks")

        # 5. Make sample decisions
        print("\n" + "=" * 70)
        print("Making Sample Verification Decisions...")
        print("=" * 70)
        decided = await make_sample_verification_decisions(verification_service, verifiers)
        print(f"  Made decisions on {decided} verification tasks")

        # 6. Print statistics
        print("\n" + "=" * 70)
        print("Verification Statistics...")
        print("=" * 70)
        stats = await verification_service.get_verification_statistics(company_id)
        print(f"  Total tasks: {stats['total']}")
        print(f"  By status: {stats['by_status']}")
        print(f"  By risk level: {stats['by_risk_level']}")
        print(f"  Requires second verifier: {stats['requires_second_verifier_count']}")
        print(f"  Average time to complete: {stats['average_time_to_complete_hours']:.1f} hours")
        print(f"  Pass rate: {stats['pass_rate']:.1f}%")

        print("\n" + "=" * 70)
        print("VERIFICATION WORKFLOWS SETUP COMPLETE!")
        print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())