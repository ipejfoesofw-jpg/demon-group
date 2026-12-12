"""
Runtime agent endpoints for TrustGuard AI.
Exposes live agent status from the message bus system for dashboard visualization.
"""
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from app.core.security import get_current_active_user, require_permission
from app.models.user import User
from app.agents.base import get_agent_registry, AgentRegistry

router = APIRouter(prefix="/runtime", tags=["runtime-agents"])


class AgentStatusResponse(BaseModel):
    """Runtime agent status for dashboard."""
    id: str
    name: str
    role: str
    emoji: str
    color: str
    department: str
    x: float
    y: float
    status: str
    metrics: Dict[str, Any]
    current_task: Optional[str]
    capabilities: List[str]


class PipelineStatsResponse(BaseModel):
    """Pipeline statistics from chief agent."""
    total_jobs: int
    queued: int
    active: int
    completed: int
    failed: int
    avg_duration: float


class JobStatusResponse(BaseModel):
    """Job status from pipeline."""
    job_id: str
    status: str
    stage: str
    current_agent: Optional[str]
    progress: float
    results: Optional[Dict[str, Any]] = None
    duration: Optional[float] = None


@router.get("/agents", response_model=List[AgentStatusResponse])
async def list_runtime_agents(
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Get live status of all runtime agents."""
    agents = await registry.get_all_status()
    return agents


@router.get("/agents/{agent_id}", response_model=AgentStatusResponse)
async def get_runtime_agent(
    agent_id: str,
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Get live status of a specific runtime agent."""
    agent = registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return agent.to_dict()


@router.get("/pipeline/stats", response_model=PipelineStatsResponse)
async def get_pipeline_stats(
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Get pipeline statistics from chief agent."""
    chief = registry.get("chief")
    if not chief:
        raise HTTPException(status_code=404, detail="Chief agent not found")
    return chief.get_pipeline_stats()


@router.get("/pipeline/jobs", response_model=List[JobStatusResponse])
async def list_jobs(
    status: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """List all jobs in the pipeline with optional status filter."""
    chief = registry.get("chief")
    if not chief:
        raise HTTPException(status_code=404, detail="Chief agent not found")

    jobs = await chief.list_jobs(status, limit)
    return jobs


@router.get("/pipeline/jobs/{job_id}", response_model=JobStatusResponse)
async def get_job_status(
    job_id: str,
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Get status of a specific job in the pipeline."""
    chief = registry.get("chief")
    if not chief:
        raise HTTPException(status_code=404, detail="Chief agent not found")

    status = chief.get_job_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")

    return status


@router.post("/pipeline/jobs", response_model=Dict[str, str])
async def submit_job(
    media_id: str,
    media_type: str,
    priority: int = 0,
    current_user: User = Depends(require_permission("agents:write")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Submit a new detection job to the pipeline."""
    chief = registry.get("chief")
    if not chief:
        raise HTTPException(status_code=404, detail="Chief agent not found")

    job_id = await chief.submit_job(media_id, media_type, priority)
    return {"job_id": job_id}


@router.post("/agents/{agent_id}/command", response_model=Dict[str, Any])
async def send_agent_command(
    agent_id: str,
    command: str,
    payload: Optional[Dict[str, Any]] = None,
    current_user: User = Depends(require_permission("agents:write")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Send a command to a specific agent."""
    agent = registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    # Send command via message bus
    from app.core.message_bus import Message, MessageType, get_message_bus
    message_bus = await get_message_bus()

    message = Message(
        type=MessageType.TASK_START,
        from_agent=f"api_{current_user.id}",
        to_agent=agent_id,
        payload={"command": command, **(payload or {})},
    )
    await message_bus.publish(message)

    return {"status": "command_sent", "agent_id": agent_id, "command": command}


@router.post("/redteam/run", response_model=Dict[str, str])
async def trigger_redteam_benchmark(
    current_user: User = Depends(require_permission("agents:write")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Trigger a red team benchmark run."""
    redteam = registry.get("redteam")
    if not redteam:
        raise HTTPException(status_code=404, detail="Red team agent not found")

    # Send command to run benchmark
    from app.core.message_bus import Message, MessageType, get_message_bus
    message_bus = await get_message_bus()

    message = Message(
        type=MessageType.TASK_START,
        from_agent=f"api_{current_user.id}",
        to_agent="redteam",
        payload={"command": "run_benchmark"},
    )
    await message_bus.publish(message)

    return {"status": "benchmark_started"}


@router.get("/redteam/results", response_model=Dict[str, Any])
async def get_redteam_results(
    current_user: User = Depends(require_permission("agents:read")),
    registry: AgentRegistry = Depends(get_agent_registry),
):
    """Get latest red team benchmark results."""
    redteam = registry.get("redteam")
    if not redteam:
        raise HTTPException(status_code=404, detail="Red team agent not found")

    return {
        "last_run": redteam.metrics.get("last_run"),
        "avg_flip_rate": redteam.metrics.get("avg_flip_rate"),
        "techniques_tested": redteam.metrics.get("techniques_tested"),
        "passed": redteam.metrics.get("passed"),
        "failed": redteam.metrics.get("failed"),
        "run_count": redteam.metrics.get("run_count"),
        "results": redteam.last_results,
    }


@router.get("/message-bus/history", response_model=List[Dict[str, Any]])
async def get_message_history(
    limit: int = Query(100, ge=1, le=500),
    message_type: Optional[str] = Query(None),
    current_user: User = Depends(require_permission("agents:read")),
):
    """Get message history from message bus."""
    from app.core.message_bus import get_message_bus, MessageType
    message_bus = await get_message_bus()

    if message_type:
        try:
            msg_type = MessageType(message_type)
            return message_bus.get_history(limit, msg_type)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid message type")

    return message_bus.get_history(limit)


@router.get("/message-bus/stream-info", response_model=Dict[str, Any])
async def get_stream_info(
    current_user: User = Depends(require_permission("agents:read")),
):
    """Get Redis Stream information."""
    from app.core.message_bus import get_message_bus
    message_bus = await get_message_bus()
    return await message_bus.get_stream_info()