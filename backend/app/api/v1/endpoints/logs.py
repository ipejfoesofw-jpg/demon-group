"""
Log query endpoint for dashboard log panel.

Provides API endpoints for querying structured logs with filtering,
aggregation, and real-time streaming capabilities.
"""
import asyncio
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field

from app.core.logging import (
    get_log_aggregator,
    LogAggregator,
    get_correlation_id,
    set_correlation_id,
)
from app.core.message_bus import get_message_bus, MessageBus


router = APIRouter(tags=["logs"])


# Pydantic models for request/response

class LogEntry(BaseModel):
    """Structured log entry."""
    timestamp: str
    level: str
    logger: str
    message: str
    correlation_id: Optional[str] = None
    job_id: Optional[str] = None
    agent_id: Optional[str] = None
    user_id: Optional[str] = None
    org_id: Optional[str] = None
    extra_fields: Dict[str, Any] = Field(default_factory=dict)


class LogQueryParams(BaseModel):
    """Query parameters for log filtering."""
    limit: int = Field(default=100, ge=1, le=1000)
    level: Optional[str] = None
    logger: Optional[str] = None
    correlation_id: Optional[str] = None
    agent_id: Optional[str] = None
    job_id: Optional[str] = None
    user_id: Optional[str] = None
    org_id: Optional[str] = None
    since: Optional[str] = None  # ISO format timestamp
    until: Optional[str] = None  # ISO format timestamp


class LogStats(BaseModel):
    """Log statistics for dashboard."""
    total_entries: int
    levels: Dict[str, int]
    loggers: Dict[str, int]
    agents: Dict[str, int]


class LogQueryResponse(BaseModel):
    """Response for log query."""
    entries: List[LogEntry]
    total: int
    stats: LogStats


# Dependency to get log aggregator
async def get_aggregator() -> LogAggregator:
    return get_log_aggregator()


@router.get("", response_model=LogQueryResponse)
async def query_logs(
    limit: int = Query(100, ge=1, le=1000),
    level: Optional[str] = Query(None, description="Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"),
    logger: Optional[str] = Query(None, description="Filter by logger name"),
    correlation_id: Optional[str] = Query(None, description="Filter by correlation ID"),
    agent_id: Optional[str] = Query(None, description="Filter by agent ID"),
    job_id: Optional[str] = Query(None, description="Filter by job ID"),
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    org_id: Optional[str] = Query(None, description="Filter by organization ID"),
    since: Optional[str] = Query(None, description="Filter logs after this timestamp (ISO format)"),
    until: Optional[str] = Query(None, description="Filter logs before this timestamp (ISO format)"),
    aggregator: LogAggregator = Depends(get_aggregator),
) -> LogQueryResponse:
    """
    Query structured logs with filters.

    Returns log entries matching the specified filters, most recent first.
    """
    entries = aggregator.query(
        limit=limit,
        level=level,
        logger=logger,
        correlation_id=correlation_id,
        agent_id=agent_id,
        job_id=job_id,
        user_id=user_id,
        org_id=org_id,
        since=since,
        until=until,
    )

    stats = aggregator.get_stats()

    return LogQueryResponse(
        entries=[LogEntry(**entry) for entry in entries],
        total=len(entries),
        stats=LogStats(**stats),
    )


@router.get("/stats", response_model=LogStats)
async def get_log_stats(
    aggregator: LogAggregator = Depends(get_aggregator),
) -> LogStats:
    """Get log statistics for dashboard overview."""
    stats = aggregator.get_stats()
    return LogStats(**stats)


@router.get("/correlation/{correlation_id}", response_model=LogQueryResponse)
async def get_logs_by_correlation(
    correlation_id: str,
    limit: int = Query(100, ge=1, le=1000),
    aggregator: LogAggregator = Depends(get_aggregator),
) -> LogQueryResponse:
    """
    Get all logs for a specific correlation ID (request/job trace).

    This is useful for tracing a complete request flow across all agents.
    """
    entries = aggregator.query(
        limit=limit,
        correlation_id=correlation_id,
    )

    stats = aggregator.get_stats()

    return LogQueryResponse(
        entries=[LogEntry(**entry) for entry in entries],
        total=len(entries),
        stats=LogStats(**stats),
    )


@router.get("/job/{job_id}", response_model=LogQueryResponse)
async def get_logs_by_job(
    job_id: str,
    limit: int = Query(100, ge=1, le=1000),
    aggregator: LogAggregator = Depends(get_aggregator),
) -> LogQueryResponse:
    """
    Get all logs for a specific job ID.

    This is useful for tracing a complete detection job across all agents.
    """
    entries = aggregator.query(
        limit=limit,
        job_id=job_id,
    )

    stats = aggregator.get_stats()

    return LogQueryResponse(
        entries=[LogEntry(**entry) for entry in entries],
        total=len(entries),
        stats=LogStats(**stats),
    )


@router.get("/agent/{agent_id}", response_model=LogQueryResponse)
async def get_logs_by_agent(
    agent_id: str,
    limit: int = Query(100, ge=1, le=1000),
    level: Optional[str] = Query(None),
    since: Optional[str] = Query(None),
    until: Optional[str] = Query(None),
    aggregator: LogAggregator = Depends(get_aggregator),
) -> LogQueryResponse:
    """Get all logs for a specific agent."""
    entries = aggregator.query(
        limit=limit,
        agent_id=agent_id,
        level=level,
        since=since,
        until=until,
    )

    stats = aggregator.get_stats()

    return LogQueryResponse(
        entries=[LogEntry(**entry) for entry in entries],
        total=len(entries),
        stats=LogStats(**stats),
    )


@router.websocket("/stream")
async def websocket_log_stream(
    websocket: WebSocket,
    level: Optional[str] = Query(None),
    agent_id: Optional[str] = Query(None),
    job_id: Optional[str] = Query(None),
    correlation_id: Optional[str] = Query(None),
    aggregator: LogAggregator = Depends(get_aggregator),
):
    """
    WebSocket endpoint for real-time log streaming.

    Connects to the log aggregator and streams new log entries
    as they arrive, with optional filtering.
    """
    await websocket.accept()

    # Send initial stats
    stats = aggregator.get_stats()
    await websocket.send_json({
        "type": "stats",
        "data": stats,
    })

    # Track last seen index for incremental updates
    last_index = len(aggregator.entries)

    try:
        while True:
            # Check for new entries
            current_length = len(aggregator.entries)
            if current_length > last_index:
                new_entries = list(aggregator.entries)[last_index:current_length]
                last_index = current_length

                for entry in new_entries:
                    # Apply filters
                    if level and entry.get("level") != level.upper():
                        continue
                    if agent_id and entry.get("agent_id") != agent_id:
                        continue
                    if job_id and entry.get("job_id") != job_id:
                        continue
                    if correlation_id and entry.get("correlation_id") != correlation_id:
                        continue

                    await websocket.send_json({
                        "type": "log",
                        "data": entry,
                    })

            # Send periodic stats update
            await asyncio.sleep(1.0)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "data": {"message": str(e)},
        })


@router.websocket("/stream/{correlation_id}")
async def websocket_log_stream_by_correlation(
    websocket: WebSocket,
    correlation_id: str,
    aggregator: LogAggregator = Depends(get_aggregator),
):
    """
    WebSocket endpoint for real-time log streaming filtered by correlation ID.

    Useful for watching a specific request/job trace in real-time.
    """
    await websocket.accept()

    # Send existing entries for this correlation ID
    entries = aggregator.query(
        limit=1000,
        correlation_id=correlation_id,
    )

    for entry in reversed(entries):  # Send oldest first
        await websocket.send_json({
            "type": "log",
            "data": entry,
        })

    # Track last seen index
    last_index = len(aggregator.entries)

    try:
        while True:
            current_length = len(aggregator.entries)
            if current_length > last_index:
                new_entries = list(aggregator.entries)[last_index:current_length]
                last_index = current_length

                for entry in new_entries:
                    if entry.get("correlation_id") == correlation_id:
                        await websocket.send_json({
                            "type": "log",
                            "data": entry,
                        })

            await asyncio.sleep(0.5)

    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_json({
            "type": "error",
            "data": {"message": str(e)},
        })