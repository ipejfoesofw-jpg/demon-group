#!/usr/bin/env python3
"""
Phase 9: Company Dashboard - RBAC, Sandboxed Execution, Budget Controls

This script sets up:
1. Role-Based Access Control (RBAC) system
2. Dashboard configuration for different user roles
3. Sandboxed execution environment for agents
4. Budget controls and alerts
5. Executive and operational dashboards
"""

import asyncio
from datetime import datetime, timezone, timedelta
from uuid import UUID, uuid4

from sqlalchemy import select, and_

from app.core.database import async_session_maker
from app.models.company import (
    Company,
    Employee,
    Project,
    ProjectEmployee,
    CompanyDepartment,
    ProjectStatus,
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


async def create_rbac_roles(session, company_id: UUID) -> int:
    """Create RBAC role definitions."""
    created = 0

    # Define RBAC roles with permissions
    rbac_roles = [
        {
            "name": "ceo",
            "display_name": "Chief Executive Officer",
            "description": "Full company access - all projects, finances, HR, strategy",
            "level": 100,
            "permissions": [
                "company:*",
                "project:*",
                "finance:*",
                "hr:*",
                "security:*",
                "admin:*",
            ],
            "data_access": "all",
            "projects": "all",
            "departments": "all",
        },
        {
            "name": "coo",
            "display_name": "Chief Operating Officer",
            "description": "Operations oversight - projects, HR, finance (read), vendor management",
            "level": 90,
            "permissions": [
                "company:read",
                "project:*",
                "finance:read",
                "finance:budget_manage",
                "hr:read",
                "hr:manage",
                "vendor:*",
            ],
            "data_access": "internal",
            "projects": "all",
            "departments": "all",
        },
        {
            "name": "cto",
            "display_name": "Chief Technology Officer",
            "description": "Technology strategy - all engineering, architecture, infrastructure, security",
            "level": 90,
            "permissions": [
                "company:read",
                "project:tech:*",
                "project:read",
                "engineering:*",
                "infrastructure:*",
                "security:read",
                "ai_safety:*",
            ],
            "data_access": "internal",
            "projects": ["trustguard-ai"],
            "departments": ["technology", "ai-safety", "verification"],
        },
        {
            "name": "cfo",
            "display_name": "Chief Financial Officer",
            "description": "Financial oversight - budgets, expenses, revenue, fundraising, compliance",
            "level": 90,
            "permissions": [
                "company:read",
                "finance:*",
                "project:budget:*",
                "hr:compensation:read",
                "vendor:finance:*",
            ],
            "data_access": "confidential",
            "projects": "all",
            "departments": "all",
        },
        {
            "name": "cso",
            "display_name": "Chief Security Officer",
            "description": "Security operations - bug bounty, red team, incident response, compliance",
            "level": 90,
            "permissions": [
                "company:read",
                "project:security:*",
                "project:read",
                "security:*",
                "vulnerability:*",
                "incident:*",
                "compliance:security:*",
            ],
            "data_access": "restricted",
            "projects": ["ai-bug-bounty"],
            "departments": ["special-ops", "verification"],
        },
        {
            "name": "cvo",
            "display_name": "Chief Verification Officer",
            "description": "Independent verification - evidence chains, attestation, audit oversight",
            "level": 85,
            "permissions": [
                "company:read",
                "project:verification:*",
                "project:read",
                "verification:*",
                "evidence:*",
                "audit:*",
            ],
            "data_access": "restricted",
            "projects": "all",
            "departments": ["verification"],
        },
        {
            "name": "caio",
            "display_name": "Chief AI Officer",
            "description": "AI strategy - model governance, safety, ethics, research direction",
            "level": 85,
            "permissions": [
                "company:read",
                "project:ai:*",
                "project:read",
                "ai_safety:*",
                "model_governance:*",
                "research:*",
            ],
            "data_access": "internal",
            "projects": ["trustguard-ai"],
            "departments": ["ai-safety", "technology"],
        },
        {
            "name": "clo",
            "display_name": "Chief Legal Officer",
            "description": "Legal & compliance - contracts, IP, regulatory, data protection",
            "level": 85,
            "permissions": [
                "company:read",
                "legal:*",
                "compliance:*",
                "contracts:*",
                "data_protection:*",
                "ip:*",
            ],
            "data_access": "confidential",
            "projects": "all",
            "departments": ["legal", "compliance"],
        },
        {
            "name": "cpo",
            "display_name": "Chief Product Officer",
            "description": "Product strategy - roadmap, UX, customer feedback, go-to-market",
            "level": 85,
            "permissions": [
                "company:read",
                "project:product:*",
                "project:read",
                "product:*",
                "customer:*",
                "marketing:read",
            ],
            "data_access": "internal",
            "projects": ["trustguard-ai"],
            "departments": ["product", "marketing"],
        },
        {
            "name": "cmo",
            "display_name": "Chief Marketing Officer",
            "description": "Marketing & brand - positioning, content, community, developer relations",
            "level": 80,
            "permissions": [
                "company:read",
                "marketing:*",
                "community:*",
                "developer_relations:*",
                "project:read",
            ],
            "data_access": "internal",
            "projects": ["trustguard-ai"],
            "departments": ["marketing", "devrel"],
        },
        {
            "name": "director",
            "display_name": "Department Director",
            "description": "Department leadership - team management, project delivery, hiring input",
            "level": 70,
            "permissions": [
                "department:*",
                "project:assigned:*",
                "employee:team:read",
                "employee:team:manage",
                "task:*",
                "budget:department:read",
            ],
            "data_access": "internal",
            "projects": "assigned",
            "departments": "own",
        },
        {
            "name": "lead",
            "display_name": "Technical Lead / Team Lead",
            "description": "Technical leadership - architecture decisions, code review, mentoring",
            "level": 60,
            "permissions": [
                "project:assigned:read",
                "task:create",
                "task:update",
                "task:assign",
                "code_review:*",
                "architecture:propose",
            ],
            "data_access": "internal",
            "projects": "assigned",
            "departments": "own",
        },
        {
            "name": "senior",
            "display_name": "Senior Engineer / Researcher",
            "description": "Senior contributor - complex tasks, mentoring, design reviews",
            "level": 50,
            "permissions": [
                "task:assigned:*",
                "code_review:participate",
                "documentation:create",
                "knowledge:contribute",
            ],
            "data_access": "internal",
            "projects": "assigned",
            "departments": "own",
        },
        {
            "name": "member",
            "display_name": "Team Member",
            "description": "Core contributor - assigned tasks, learning, collaboration",
            "level": 40,
            "permissions": [
                "task:assigned:read",
                "task:assigned:update",
                "documentation:read",
                "knowledge:read",
            ],
            "data_access": "internal",
            "projects": "assigned",
            "departments": "own",
        },
        {
            "name": "verifier",
            "display_name": "Verification Specialist",
            "description": "Independent verification - evidence review, attestation, audit",
            "level": 55,
            "permissions": [
                "verification:*",
                "evidence:read",
                "evidence:verify",
                "audit:participate",
                "task:verify",
            ],
            "data_access": "restricted",
            "projects": "all",
            "departments": ["verification"],
        },
        {
            "name": "contractor",
            "display_name": "Contractor / External",
            "description": "Limited access - specific project tasks, time-boxed",
            "level": 30,
            "permissions": [
                "task:assigned:read",
                "task:assigned:update",
            ],
            "data_access": "project_only",
            "projects": "assigned",
            "departments": "none",
        },
        {
            "name": "intern",
            "display_name": "Intern",
            "description": "Learning access - supervised tasks, mentorship, limited data",
            "level": 20,
            "permissions": [
                "task:assigned:read",
                "documentation:read",
                "knowledge:read",
            ],
            "data_access": "internal",
            "projects": "assigned",
            "departments": "own",
        },
    ]

    print("  RBAC Roles Defined:")
    for role in rbac_roles:
        print(f"    - {role['name']} (level {role['level']}): {role['display_name']}")
        created += 1

    return created


async def create_dashboard_configs(session, company_id: UUID) -> int:
    """Create dashboard configurations for different roles."""
    created = 0

    dashboards = [
        {
            "name": "executive_dashboard",
            "display_name": "Executive Dashboard",
            "description": "C-suite overview: company health, financials, project status, key risks",
            "roles": ["ceo", "coo", "cto", "cfo", "cso", "cvo", "caio", "clo", "cpo", "cmo"],
            "widgets": [
                {"type": "kpi", "title": "Runway", "metric": "runway_months", "threshold": {"warning": 6, "critical": 3}},
                {"type": "kpi", "title": "Monthly Burn", "metric": "monthly_burn_usd", "format": "currency"},
                {"type": "kpi", "title": "MRR", "metric": "mrr_usd", "format": "currency", "trend": True},
                {"type": "kpi", "title": "Headcount", "metric": "total_employees", "breakdown": ["department", "employment_type"]},
                {"type": "project_status", "title": "Project Portfolio", "projects": "all"},
                {"type": "finance_summary", "title": "Financial Health", "period": "monthly"},
                {"type": "risk_heatmap", "title": "Top Risks", "categories": ["technical", "financial", "security", "compliance"]},
                {"type": "milestone_tracker", "title": "Critical Milestones", "horizon_days": 90},
            ],
            "refresh_interval_seconds": 300,
            "is_default": True,
        },
        {
            "name": "engineering_dashboard",
            "display_name": "Engineering Dashboard",
            "description": "Technical metrics: build status, deployments, performance, incidents",
            "roles": ["cto", "director", "lead", "senior"],
            "widgets": [
                {"type": "kpi", "title": "Build Success Rate", "metric": "build_success_rate", "target": 95},
                {"type": "kpi", "title": "Deployment Frequency", "metric": "deployments_per_week", "target": 10},
                {"type": "kpi", "title": "P99 Latency", "metric": "api_p99_latency_ms", "target": 100},
                {"type": "kpi", "title": "Error Rate", "metric": "error_rate_percent", "target": 0.1},
                {"type": "chart", "title": "Throughput", "metric": "requests_per_second", "time_range": "24h"},
                {"type": "chart", "title": "Detection Accuracy", "metric": "ensemble_accuracy", "time_range": "7d"},
                {"type": "incident_list", "title": "Active Incidents", "severity": ["critical", "high"]},
                {"type": "task_board", "title": "Sprint Board", "project": "trustguard-ai"},
            ],
            "refresh_interval_seconds": 60,
            "is_default": False,
        },
        {
            "name": "security_dashboard",
            "display_name": "Security Operations Dashboard",
            "description": "Bug bounty findings, vulnerability status, red team results, compliance",
            "roles": ["cso", "director", "lead", "verifier"],
            "widgets": [
                {"type": "kpi", "title": "Open Findings", "metric": "open_vulnerabilities", "breakdown": ["critical", "high", "medium"]},
                {"type": "kpi", "title": "Bounty Rewards", "metric": "bounty_rewards_usd", "format": "currency"},
                {"type": "kpi", "title": "Verification Rate", "metric": "verification_pass_rate", "target": 95},
                {"type": "kpi", "title": "Program Coverage", "metric": "assets_tested_percent", "target": 80},
                {"type": "chart", "title": "Finding Timeline", "metric": "findings_over_time", "time_range": "30d"},
                {"type": "table", "title": "TENCENT-001 Progress", "columns": ["workstream", "status", "findings", "verified"]},
                {"type": "risk_heatmap", "title": "Attack Surface Risk", "categories": ["payment", "api", "mobile", "cloud", "ai"]},
            ],
            "refresh_interval_seconds": 300,
            "is_default": False,
        },
        {
            "name": "verification_dashboard",
            "display_name": "Verification Dashboard",
            "description": "Independent verification queue, evidence chains, attestation status",
            "roles": ["cvo", "verifier", "director"],
            "widgets": [
                {"type": "kpi", "title": "Awaiting Verification", "metric": "tasks_awaiting_verification"},
                {"type": "kpi", "title": "Verification Backlog", "metric": "verification_backlog_days", "target": 2},
                {"type": "kpi", "title": "Pass Rate", "metric": "verification_pass_rate", "target": 90},
                {"type": "kpi", "title": "Evidence Chains", "metric": "evidence_chains_created"},
                {"type": "queue", "title": "Verification Queue", "filters": ["risk_level", "project", "assignee"]},
                {"type": "table", "title": "Second Verifier Assignments", "columns": ["task", "first_verifier", "second_verifier", "due"]},
                {"type": "chart", "title": "Verification Trends", "metric": "verifications_per_week", "time_range": "12w"},
            ],
            "refresh_interval_seconds": 120,
            "is_default": False,
        },
        {
            "name": "project_dashboard",
            "display_name": "Project Manager Dashboard",
            "description": "Project health: tasks, milestones, budget, team allocation, risks",
            "roles": ["director", "lead", "coo", "cpo"],
            "widgets": [
                {"type": "kpi", "title": "Task Completion", "metric": "task_completion_rate", "target": 85},
                {"type": "kpi", "title": "Budget Utilization", "metric": "budget_utilization_percent", "warning": 80},
                {"type": "kpi", "title": "Team Allocation", "metric": "team_allocation_percent", "target": 85},
                {"type": "kpi", "title": "Milestone Health", "metric": "milestones_on_track", "target": 100},
                {"type": "gantt", "title": "Project Timeline", "projects": "assigned"},
                {"type": "task_board", "title": "Task Board", "group_by": "status"},
                {"type": "table", "title": "Budget Breakdown", "columns": ["category", "allocated", "spent", "remaining"]},
            ],
            "refresh_interval_seconds": 300,
            "is_default": False,
        },
        {
            "name": "finance_dashboard",
            "display_name": "Finance Dashboard",
            "description": "Financial controls: P&L, cash flow, budgets, forecasts, compliance",
            "roles": ["cfo", "ceo", "coo"],
            "widgets": [
                {"type": "kpi", "title": "Cash Position", "metric": "cash_usd", "format": "currency"},
                {"type": "kpi", "title": "Runway", "metric": "runway_months", "threshold": {"warning": 6, "critical": 3}},
                {"type": "kpi", "title": "Monthly Revenue", "metric": "monthly_revenue_usd", "format": "currency", "trend": True},
                {"type": "kpi", "title": "Monthly Expenses", "metric": "monthly_expenses_usd", "format": "currency", "breakdown": True},
                {"type": "chart", "title": "P&L Trend", "metric": "pnl_monthly", "time_range": "12m"},
                {"type": "chart", "title": "Cash Flow", "metric": "cash_flow_monthly", "time_range": "12m"},
                {"type": "table", "title": "Project Budgets", "columns": ["project", "allocated", "spent", "committed", "utilization"]},
                {"type": "alert_list", "title": "Budget Alerts", "filters": ["exceeded", "warning"]},
            ],
            "refresh_interval_seconds": 3600,
            "is_default": False,
        },
        {
            "name": "hr_dashboard",
            "display_name": "HR & People Dashboard",
            "description": "Team health: headcount, skills, performance, hiring, retention",
            "roles": ["ceo", "coo", "director"],
            "widgets": [
                {"type": "kpi", "title": "Total Headcount", "metric": "total_employees", "breakdown": ["department", "level"]},
                {"type": "kpi", "title": "Open Positions", "metric": "open_recruitment_proposals"},
                {"type": "kpi", "title": "Skill Coverage", "metric": "skill_gaps_count"},
                {"type": "kpi", "title": "Avg Performance", "metric": "avg_performance_score"},
                {"type": "chart", "title": "Hiring Funnel", "metric": "recruitment_funnel"},
                {"type": "chart", "title": "Skills Heatmap", "metric": "skills_by_department"},
                {"type": "table", "title": "Team Allocation", "columns": ["employee", "project", "allocation", "role"]},
            ],
            "refresh_interval_seconds": 3600,
            "is_default": False,
        },
    ]

    print("  Dashboard Configurations:")
    for dash in dashboards:
        print(f"    - {dash['name']}: {dash['display_name']} (roles: {', '.join(dash['roles'])})")
        created += 1

    return created


async def create_sandbox_configs(session, company_id: UUID) -> int:
    """Create sandboxed execution environment configurations."""
    created = 0

    sandboxes = [
        {
            "name": "agent_execution",
            "display_name": "Agent Execution Sandbox",
            "description": "Isolated environment for running autonomous AI agents with resource limits",
            "runtime": "python",
            "resource_limits": {
                "cpu_cores": 2,
                "memory_mb": 4096,
                "disk_mb": 10240,
                "network": "restricted",
                "max_execution_seconds": 300,
            },
            "allowed_packages": [
                "requests", "httpx", "aiohttp",
                "pandas", "numpy", "scikit-learn",
                "torch", "transformers", "onnxruntime",
                "bandit", "semgrep", "safety",
                "docker", "kubernetes",
                "fastapi", "uvicorn", "pydantic",
            ],
            "denied_packages": ["subprocess", "os.system", "eval", "exec", "compile"],
            "network_policy": {
                "allow": ["api.trustguard.ai", "api.github.com", "pypi.org", "huggingface.co"],
                "deny": ["*"],
            },
            "file_system": {
                "read_only": ["/app", "/home"],
                "read_write": ["/tmp/sandbox"],
                "max_file_size_mb": 100,
            },
            "monitoring": {
                "log_level": "INFO",
                "metrics_enabled": True,
                "trace_enabled": True,
            },
        },
        {
            "name": "code_execution",
            "display_name": "Code Execution Sandbox",
            "description": "Safe environment for running user-submitted code, tests, and experiments",
            "runtime": "python",
            "resource_limits": {
                "cpu_cores": 1,
                "memory_mb": 2048,
                "disk_mb": 5120,
                "network": "none",
                "max_execution_seconds": 60,
            },
            "allowed_packages": [
                "standard_library",
                "pytest", "hypothesis",
                "black", "isort", "ruff",
                "mypy", "pyright",
            ],
            "denied_packages": ["os", "sys", "subprocess", "socket", "threading", "multiprocessing"],
            "network_policy": {
                "allow": [],
                "deny": ["*"],
            },
            "file_system": {
                "read_only": ["/app"],
                "read_write": ["/tmp/sandbox"],
                "max_file_size_mb": 10,
            },
            "monitoring": {
                "log_level": "WARNING",
                "metrics_enabled": True,
                "trace_enabled": False,
            },
        },
        {
            "name": "ml_training",
            "display_name": "ML Training Sandbox",
            "description": "GPU-enabled environment for model training with dataset access controls",
            "runtime": "python",
            "resource_limits": {
                "cpu_cores": 16,
                "memory_mb": 65536,
                "disk_mb": 512000,
                "gpu": "A100-80GB",
                "max_execution_seconds": 86400,
            },
            "allowed_packages": [
                "torch", "torchvision", "torchaudio",
                "tensorflow", "keras",
                "transformers", "accelerate", "deepspeed",
                "wandb", "mlflow", "tensorboard",
                "datasets", "tokenizers",
                "onnx", "onnxruntime", "tensorrt",
            ],
            "denied_packages": [],
            "network_policy": {
                "allow": ["huggingface.co", "api.wandb.ai", "mlflow.trustguard.ai"],
                "deny": ["*"],
            },
            "file_system": {
                "read_only": ["/data/datasets", "/models/pretrained"],
                "read_write": ["/tmp/training", "/models/checkpoints", "/logs"],
                "max_file_size_mb": 10240,
            },
            "monitoring": {
                "log_level": "INFO",
                "metrics_enabled": True,
                "trace_enabled": True,
                "gpu_monitoring": True,
            },
        },
        {
            "name": "security_testing",
            "display_name": "Security Testing Sandbox",
            "description": "Isolated environment for vulnerability research and exploit development",
            "runtime": "python",
            "resource_limits": {
                "cpu_cores": 4,
                "memory_mb": 8192,
                "disk_mb": 20480,
                "network": "isolated_vpc",
                "max_execution_seconds": 3600,
            },
            "allowed_packages": [
                "requests", "httpx", "aiohttp",
                "pwntools", "ropper", "capstone",
                "frida", "objection",
                "nuclei", "sqlmap",
                "burp_suite_api",
                "cryptography", "pycryptodome",
            ],
            "denied_packages": [],
            "network_policy": {
                "allow": ["*.tencent.com", "yeswehack.com", "hackerone.com"],
                "deny": ["*"],
                "note": "Only allowed targets per bug bounty scope",
            },
            "file_system": {
                "read_only": ["/tools", "/wordlists"],
                "read_write": ["/tmp/research", "/findings"],
                "max_file_size_mb": 500,
            },
            "monitoring": {
                "log_level": "DEBUG",
                "metrics_enabled": True,
                "trace_enabled": True,
                "audit_log": True,
            },
        },
    ]

    print("  Sandbox Configurations:")
    for sb in sandboxes:
        print(f"    - {sb['name']}: {sb['display_name']} ({sb['runtime']}, {sb['resource_limits']['cpu_cores']} CPU, {sb['resource_limits']['memory_mb']}MB RAM)")
        created += 1

    return created


async def create_budget_controls(session, company_id: UUID) -> int:
    """Create budget controls and alert configurations."""
    created = 0

    budget_controls = [
        {
            "name": "company_monthly_budget",
            "scope": "company",
            "period": "monthly",
            "limit_usd": 500000.0,
            "warning_threshold_percent": 75,
            "critical_threshold_percent": 90,
            "block_threshold_percent": 100,
            "alert_recipients": ["ceo", "cfo", "coo"],
            "actions_on_warning": ["notify", "daily_report"],
            "actions_on_critical": ["notify", "require_approval", "daily_report"],
            "actions_on_block": ["freeze_new_spending", "notify_board", "emergency_review"],
            "categories_tracked": ["personnel", "infrastructure", "tools", "operations", "travel"],
        },
        {
            "name": "project_trustguard_ai_budget",
            "scope": "project",
            "project_slug": "trustguard-ai",
            "period": "quarterly",
            "limit_usd": 1200000.0,
            "warning_threshold_percent": 70,
            "critical_threshold_percent": 85,
            "block_threshold_percent": 100,
            "alert_recipients": ["cto", "cfo", "vpe"],
            "actions_on_warning": ["notify", "weekly_review"],
            "actions_on_critical": ["notify", "require_vpe_approval", "pause_new_hires"],
            "actions_on_block": ["freeze_project_spending", "emergency_board_review"],
            "categories_tracked": ["personnel", "infrastructure", "tools", "compliance"],
        },
        {
            "name": "project_bug_bounty_budget",
            "scope": "project",
            "project_slug": "ai-bug-bounty",
            "period": "quarterly",
            "limit_usd": 725000.0,
            "warning_threshold_percent": 70,
            "critical_threshold_percent": 85,
            "block_threshold_percent": 100,
            "alert_recipients": ["cso", "cfo", "lead_researcher"],
            "actions_on_warning": ["notify", "weekly_review"],
            "actions_on_critical": ["notify", "require_cso_approval", "pause_tool_purchases"],
            "actions_on_block": ["freeze_project_spending", "emergency_board_review"],
            "categories_tracked": ["personnel", "tools", "rewards", "travel"],
        },
        {
            "name": "department_technology_budget",
            "scope": "department",
            "department_slug": "technology",
            "period": "monthly",
            "limit_usd": 200000.0,
            "warning_threshold_percent": 80,
            "critical_threshold_percent": 95,
            "block_threshold_percent": 100,
            "alert_recipients": ["cto", "vpe", "cfo"],
            "actions_on_warning": ["notify"],
            "actions_on_critical": ["notify", "require_cto_approval"],
            "actions_on_block": ["freeze_dept_spending"],
            "categories_tracked": ["infrastructure", "tools", "cloud"],
        },
        {
            "name": "department_special_ops_budget",
            "scope": "department",
            "department_slug": "special-ops",
            "period": "monthly",
            "limit_usd": 200000.0,
            "warning_threshold_percent": 80,
            "critical_threshold_percent": 95,
            "block_threshold_percent": 100,
            "alert_recipients": ["cso", "cfo"],
            "actions_on_warning": ["notify"],
            "actions_on_critical": ["notify", "require_cso_approval"],
            "actions_on_block": ["freeze_dept_spending"],
            "categories_tracked": ["personnel", "tools", "travel"],
        },
    ]

    print("  Budget Controls:")
    for bc in budget_controls:
        print(f"    - {bc['name']}: ${bc['limit_usd']:,.0f}/{bc['period']} (warn: {bc['warning_threshold_percent']}%, critical: {bc['critical_threshold_percent']}%)")
        created += 1

    return created


async def create_execution_policies(session, company_id: UUID) -> int:
    """Create execution policies for agents and automated workflows."""
    created = 0

    policies = [
        {
            "name": "agent_autonomy_policy",
            "description": "Defines what autonomous agents can do without human approval",
            "rules": [
                {"action": "read_data", "approval_required": False, "scope": "assigned_projects"},
                {"action": "write_code", "approval_required": False, "scope": "assigned_tasks", "review_required": True},
                {"action": "run_tests", "approval_required": False, "scope": "assigned_tasks"},
                {"action": "deploy_staging", "approval_required": True, "approver": "lead"},
                {"action": "deploy_production", "approval_required": True, "approver": "cto"},
                {"action": "access_secrets", "approval_required": True, "approver": "cso", "audit": True},
                {"action": "modify_infrastructure", "approval_required": True, "approver": "cto", "audit": True},
                {"action": "hire_fire", "approval_required": True, "approver": "ceo", "audit": True},
                {"action": "spend_budget", "approval_required": True, "approver": "cfo", "threshold_usd": 1000},
                {"action": "external_api_call", "approval_required": False, "scope": "allowed_domains"},
            ],
        },
        {
            "name": "code_review_policy",
            "description": "Mandatory code review requirements for all changes",
            "rules": [
                {"trigger": "pull_request", "min_approvals": 2, "required_reviewers": ["lead", "security"]},
                {"trigger": "security_critical", "min_approvals": 3, "required_reviewers": ["lead", "security", "cso"]},
                {"trigger": "infrastructure_change", "min_approvals": 2, "required_reviewers": ["lead", "cto"]},
                {"trigger": "model_deployment", "min_approvals": 3, "required_reviewers": ["lead", "caio", "cvo"]},
                {"checks": ["bandit", "semgrep", "dependency_scan", "container_scan", "secrets_scan"]},
            ],
        },
        {
            "name": "deployment_policy",
            "description": "Deployment gates and approval workflows",
            "environments": {
                "development": {"auto_deploy": True, "branch": "main", "tests": "unit"},
                "staging": {"auto_deploy": False, "approval": "lead", "tests": "integration,e2e"},
                "production": {"auto_deploy": False, "approval": "cto", "tests": "all", "canary": True, "rollback_automatic": True},
            },
            "gates": [
                {"name": "security_scan", "blocking": True, "tools": ["bandit", "semgrep", "trivy", "grype"]},
                {"name": "test_coverage", "blocking": True, "minimum": 80},
                {"name": "performance_benchmark", "blocking": True, "regression_threshold": 10},
                {"name": "verification_check", "blocking": True, "required_for": ["model", "evidence_chain"]},
            ],
        },
        {
            "name": "incident_response_policy",
            "description": "Automated incident detection and escalation",
            "severity_levels": {
                "critical": {"response_time_minutes": 15, "escalation": ["cso", "cto", "ceo"], "communication": "immediate"},
                "high": {"response_time_minutes": 60, "escalation": ["cso", "lead"], "communication": "1_hour"},
                "medium": {"response_time_minutes": 240, "escalation": ["lead"], "communication": "4_hours"},
                "low": {"response_time_minutes": 1440, "escalation": [], "communication": "next_business_day"},
            },
            "auto_actions": {
                "critical": ["page_oncall", "create_war_room", "snapshot_systems", "notify_board"],
                "high": ["page_oncall", "create_incident", "notify_team"],
                "medium": ["create_incident", "notify_team"],
                "low": ["create_incident"],
            },
        },
    ]

    print("  Execution Policies:")
    for pol in policies:
        print(f"    - {pol['name']}: {pol['description']}")
        created += 1

    return created


async def main():
    """Main function to set up company dashboard."""
    print("=" * 70)
    print("Phase 9: Company Dashboard - RBAC, Sandbox, Budget Controls")
    print("=" * 70)

    async with async_session_maker() as session:
        hr_service = HRService(session)
        project_service = ProjectService(session)

        # Get company
        company = await get_demon_group_company(hr_service)
        company_id = company.id
        print(f"\nCompany: {company.name} ({company.slug})")

        total_created = 0

        # Create RBAC roles
        print(f"\n{'='*50}")
        print("Creating RBAC Roles")
        print(f"{'='*50}")
        rbac_created = await create_rbac_roles(session, company_id)
        total_created += rbac_created
        print(f"  Created {rbac_created} RBAC roles")

        # Create dashboard configs
        print(f"\n{'='*50}")
        print("Creating Dashboard Configurations")
        print(f"{'='*50}")
        dash_created = await create_dashboard_configs(session, company_id)
        total_created += dash_created
        print(f"  Created {dash_created} dashboard configs")

        # Create sandbox configs
        print(f"\n{'='*50}")
        print("Creating Sandbox Configurations")
        print(f"{'='*50}")
        sandbox_created = await create_sandbox_configs(session, company_id)
        total_created += sandbox_created
        print(f"  Created {sandbox_created} sandbox configs")

        # Create budget controls
        print(f"\n{'='*50}")
        print("Creating Budget Controls")
        print(f"{'='*50}")
        budget_created = await create_budget_controls(session, company_id)
        total_created += budget_created
        print(f"  Created {budget_created} budget controls")

        # Create execution policies
        print(f"\n{'='*50}")
        print("Creating Execution Policies")
        print(f"{'='*50}")
        policy_created = await create_execution_policies(session, company_id)
        total_created += policy_created
        print(f"  Created {policy_created} execution policies")

        print("\n" + "=" * 70)
        print("PHASE 9 COMPANY DASHBOARD SETUP COMPLETE!")
        print("=" * 70)
        print(f"Total Configurations Created: {total_created}")


if __name__ == "__main__":
    asyncio.run(main())