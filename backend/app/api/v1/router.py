"""Main API v1 router."""
from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    users,
    organizations,
    agents,
    skills,
    tasks,
    investigations,
    boardroom,
    marketing,
    approvals,
    audit,
    finance,
    runtime_agents,
    logs,
    company,
)

api_router = APIRouter()

# Core
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])

# Agents & Skills
api_router.include_router(agents.router, prefix="/agents", tags=["agents"])
api_router.include_router(skills.router, prefix="/skills", tags=["skills"])

# Runtime Agents (live message bus agents)
api_router.include_router(runtime_agents.router, prefix="", tags=["runtime-agents"])

# Tasks
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])

# Investigations
api_router.include_router(investigations.router, prefix="/investigations", tags=["investigations"])

# Boardroom
api_router.include_router(boardroom.router, prefix="/boardroom", tags=["boardroom"])

# Marketing
api_router.include_router(marketing.router, prefix="/marketing", tags=["marketing"])

# Approvals
api_router.include_router(approvals.router, prefix="/approvals", tags=["approvals"])

# Audit
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])

# Finance
api_router.include_router(finance.router, prefix="/finance", tags=["finance"])

# Logs
api_router.include_router(logs.router, prefix="/logs", tags=["logs"])

# Company (DEMON GROUP)
api_router.include_router(company.router, prefix="/company", tags=["company"])
api_router.include_router(company.project_router, prefix="/company", tags=["projects"])
api_router.include_router(company.verification_router, prefix="/company", tags=["verification"])