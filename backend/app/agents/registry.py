"""
AgentRegistry - Agent Discovery, Registration, and Health Monitoring

Provides centralized agent management with:
- Agent registration and deregistration
- Health checks and heartbeat monitoring
- Capability-based agent discovery
- Load-aware agent selection
- Integration with MessageBus for agent communication
"""

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Optional
from enum import Enum

import redis.asyncio as redis
from redis.asyncio import Redis

from app.agents.correlation import CorrelationContext, get_correlation_id
from app.core.logging import get_logger

logger = get_logger("agents.registry")


class AgentStatus(Enum):
    """Agent lifecycle status."""
    STARTING = "starting"
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    STOPPING = "stopping"
    STOPPED = "stopped"


class AgentCapability(Enum):
    """Standard agent capabilities."""
    C2PA_VERIFICATION = "c2pa_verification"
    ENSEMBLE_DETECTION = "ensemble_detection"
    EVIDENCE_CHAIN = "evidence_chain"
    ATTESTATION = "attestation"
    RED_TEAM = "red_team"
    INVESTIGATION = "investigation"
    MARKETING = "marketing"
    BOARDROOM = "boardroom"
    CHIEF_ORCHESTRATION = "chief_orchestration"


@dataclass
class AgentConfig:
    """Agent configuration."""
    agent_id: str
    agent_type: str
    name: str
    capabilities: list[AgentCapability] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    max_concurrent_tasks: int = 10
    heartbeat_interval: int = 30  # seconds
    health_check_timeout: int = 10  # seconds


@dataclass
class AgentInfo:
    """Runtime agent information."""
    config: AgentConfig
    status: AgentStatus = AgentStatus.STARTING
    registered_at: datetime = field(default_factory=datetime.utcnow)
    last_heartbeat: Optional[datetime] = None
    current_load: int = 0
    total_tasks_processed: int = 0
    failed_tasks: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def is_healthy(self) -> bool:
        """Check if agent is considered healthy."""
        if self.status not in (AgentStatus.HEALTHY, AgentStatus.DEGRADED):
            return False
        if self.last_heartbeat is None:
            return False
        # Consider unhealthy if no heartbeat for 2x interval
        max_age = timedelta(seconds=self.config.heartbeat_interval * 2)
        return datetime.utcnow() - self.last_heartbeat < max_age

    @property
    def load_factor(self) -> float:
        """Current load as fraction of capacity (0.0 to 1.0)."""
        if self.config.max_concurrent_tasks <= 0:
            return 1.0
        return self.current_load / self.config.max_concurrent_tasks

    @property
    def success_rate(self) -> float:
        """Task success rate (0.0 to 1.0)."""
        total = self.total_tasks_processed
        if total == 0:
            return 1.0
        return 1.0 - (self.failed_tasks / total)


@dataclass
class AgentRegistration:
    """Agent registration data for persistence."""
    agent_id: str
    agent_type: str
    name: str
    capabilities: list[str]
    metadata: dict[str, Any]
    max_concurrent_tasks: int
    heartbeat_interval: int
    registered_at: str
    status: str


class AgentRegistry:
    """
    Centralized agent registry with health monitoring.

    Uses Redis for distributed state persistence and pub/sub for real-time updates.
    """

    def __init__(
        self,
        redis_client: Redis,
        registry_key: str = "agents:registry",
        health_check_interval: int = 10,
    ):
        self.redis = redis_client
        self.registry_key = registry_key
        self.health_check_interval = health_check_interval
        self._agents: dict[str, AgentInfo] = {}
        self._running = False
        self._health_check_task: Optional[asyncio.Task] = None
        self._pubsub: Optional[redis.client.PubSub] = None
        self._local_agent_id: Optional[str] = None

    async def initialize(self) -> None:
        """Initialize registry and load existing agents."""
        await self._load_agents()
        logger.info("AgentRegistry initialized", agent_count=len(self._agents))

    async def _load_agents(self) -> None:
        """Load agents from Redis."""
        agents_data = await self.redis.hgetall(self.registry_key)
        for agent_id, data in agents_data.items():
            try:
                reg = AgentRegistration.parse_raw(data)
                config = AgentConfig(
                    agent_id=reg.agent_id,
                    agent_type=reg.agent_type,
                    name=reg.name,
                    capabilities=[AgentCapability(c) for c in reg.capabilities],
                    metadata=reg.metadata,
                    max_concurrent_tasks=reg.max_concurrent_tasks,
                    heartbeat_interval=reg.heartbeat_interval,
                )
                info = AgentInfo(
                    config=config,
                    status=AgentStatus(reg.status),
                )
                self._agents[agent_id] = info
            except Exception as e:
                logger.error("Failed to load agent", agent_id=agent_id, error=str(e))

    async def start(self, local_agent_id: Optional[str] = None) -> None:
        """Start health monitoring."""
        if self._running:
            return

        self._local_agent_id = local_agent_id
        self._running = True
        self._health_check_task = asyncio.create_task(self._health_check_loop())

        # Subscribe to agent events
        self._pubsub = self.redis.pubsub()
        await self._pubsub.subscribe("agents:events")
        asyncio.create_task(self._event_listener())

        logger.info("AgentRegistry started", local_agent=local_agent_id)

    async def stop(self) -> None:
        """Stop health monitoring."""
        self._running = False
        if self._health_check_task:
            self._health_check_task.cancel()
            try:
                await self._health_check_task
            except asyncio.CancelledError:
                pass
        if self._pubsub:
            await self._pubsub.unsubscribe("agents:events")
            await self._pubsub.close()
        logger.info("AgentRegistry stopped")

    async def _event_listener(self) -> None:
        """Listen for agent events from other registry instances."""
        try:
            async for message in self._pubsub.listen():
                if message["type"] == "message":
                    await self._handle_event(message["data"])
        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error("Event listener error", error=str(e))

    async def _handle_event(self, data: str) -> None:
        """Handle agent event from pub/sub."""
        try:
            event = json.loads(data)
            event_type = event.get("type")
            agent_id = event.get("agent_id")

            if event_type == "heartbeat" and agent_id in self._agents:
                self._agents[agent_id].last_heartbeat = datetime.fromisoformat(event["timestamp"])
                self._agents[agent_id].current_load = event.get("current_load", 0)
                self._agents[agent_id].status = AgentStatus(event.get("status", "healthy"))

            elif event_type == "deregister" and agent_id in self._agents:
                del self._agents[agent_id]
                logger.info("Agent deregistered via event", agent_id=agent_id)
        except Exception as e:
            logger.error("Event handling error", error=str(e))

    async def register(self, config: AgentConfig) -> AgentInfo:
        """
        Register a new agent.

        Args:
            config: Agent configuration

        Returns:
            AgentInfo for the registered agent
        """
        if config.agent_id in self._agents:
            raise ValueError(f"Agent {config.agent_id} already registered")

        info = AgentInfo(config=config, status=AgentStatus.STARTING)
        self._agents[config.agent_id] = info

        # Persist to Redis
        reg = AgentRegistration(
            agent_id=config.agent_id,
            agent_type=config.agent_type,
            name=config.name,
            capabilities=[c.value for c in config.capabilities],
            metadata=config.metadata,
            max_concurrent_tasks=config.max_concurrent_tasks,
            heartbeat_interval=config.heartbeat_interval,
            registered_at=info.registered_at.isoformat(),
            status=info.status.value,
        )
        await self.redis.hset(self.registry_key, config.agent_id, reg.model_dump_json())

        # Publish registration event
        await self._publish_event("register", config.agent_id, {
            "agent_type": config.agent_type,
            "name": config.name,
            "capabilities": [c.value for c in config.capabilities],
        })

        logger.info("Agent registered", agent_id=config.agent_id, name=config.name)
        return info

    async def deregister(self, agent_id: str) -> bool:
        """
        Deregister an agent.

        Args:
            agent_id: Agent to deregister

        Returns:
            True if agent was found and deregistered
        """
        if agent_id not in self._agents:
            return False

        info = self._agents[agent_id]
        info.status = AgentStatus.STOPPING

        # Update in Redis
        await self.redis.hdel(self.registry_key, agent_id)

        # Publish deregistration event
        await self._publish_event("deregister", agent_id, {})

        del self._agents[agent_id]
        logger.info("Agent deregistered", agent_id=agent_id)
        return True

    async def heartbeat(
        self,
        agent_id: str,
        status: AgentStatus = AgentStatus.HEALTHY,
        current_load: int = 0,
    ) -> bool:
        """
        Record agent heartbeat.

        Args:
            agent_id: Agent ID
            status: Current status
            current_load: Current task load

        Returns:
            True if agent exists and heartbeat recorded
        """
        if agent_id not in self._agents:
            return False

        info = self._agents[agent_id]
        info.last_heartbeat = datetime.utcnow()
        info.status = status
        info.current_load = current_load

        # Update in Redis
        reg_data = await self.redis.hget(self.registry_key, agent_id)
        if reg_data:
            reg = AgentRegistration.parse_raw(reg_data)
            reg.status = status.value
            await self.redis.hset(self.registry_key, agent_id, reg.model_dump_json())

        # Publish heartbeat event
        await self._publish_event("heartbeat", agent_id, {
            "status": status.value,
            "current_load": current_load,
            "timestamp": info.last_heartbeat.isoformat(),
        })

        return True

    async def _publish_event(self, event_type: str, agent_id: str, data: dict) -> None:
        """Publish agent event to pub/sub."""
        event = {
            "type": event_type,
            "agent_id": agent_id,
            "timestamp": datetime.utcnow().isoformat(),
            **data,
        }
        await self.redis.publish("agents:events", json.dumps(event))

    async def _health_check_loop(self) -> None:
        """Periodic health check loop."""
        while self._running:
            try:
                await self._check_agent_health()
            except Exception as e:
                logger.error("Health check error", error=str(e))
            await asyncio.sleep(self.health_check_interval)

    async def _check_agent_health(self) -> None:
        """Check health of all registered agents."""
        now = datetime.utcnow()
        for agent_id, info in list(self._agents.items()):
            if info.last_heartbeat is None:
                # No heartbeat yet, check if starting timeout exceeded
                age = now - info.registered_at
                if age > timedelta(seconds=info.config.heartbeat_interval * 3):
                    info.status = AgentStatus.UNHEALTHY
                    logger.warning("Agent never sent heartbeat", agent_id=agent_id)
                continue

            # Check heartbeat age
            max_age = timedelta(seconds=info.config.heartbeat_interval * 2)
            if now - info.last_heartbeat > max_age:
                if info.status != AgentStatus.UNHEALTHY:
                    info.status = AgentStatus.UNHEALTHY
                    logger.warning("Agent heartbeat timeout", agent_id=agent_id)

                # Auto-deregister after extended timeout
                extended_timeout = timedelta(seconds=info.config.heartbeat_interval * 5)
                if now - info.last_heartbeat > extended_timeout:
                    await self.deregister(agent_id)
                    logger.warning("Agent auto-deregistered", agent_id=agent_id)

    def get_agent(self, agent_id: str) -> Optional[AgentInfo]:
        """Get agent info by ID."""
        return self._agents.get(agent_id)

    def get_agents_by_type(self, agent_type: str) -> list[AgentInfo]:
        """Get all agents of a specific type."""
        return [
            info for info in self._agents.values()
            if info.config.agent_type == agent_type
        ]

    def get_agents_by_capability(self, capability: AgentCapability) -> list[AgentInfo]:
        """Get all agents with a specific capability."""
        return [
            info for info in self._agents.values()
            if capability in info.config.capabilities and info.is_healthy
        ]

    def get_healthy_agents(self) -> list[AgentInfo]:
        """Get all healthy agents."""
        return [info for info in self._agents.values() if info.is_healthy]

    def select_agent(
        self,
        capability: AgentCapability,
        strategy: str = "least_loaded",
    ) -> Optional[AgentInfo]:
        """
        Select an agent for a task based on strategy.

        Strategies:
        - least_loaded: Agent with lowest load factor
        - most_capable: Agent with highest success rate
        - round_robin: Rotate through available agents
        """
        candidates = self.get_agents_by_capability(capability)
        if not candidates:
            return None

        if strategy == "least_loaded":
            return min(candidates, key=lambda a: a.load_factor)
        elif strategy == "most_capable":
            return max(candidates, key=lambda a: a.success_rate)
        elif strategy == "round_robin":
            # Simple round-robin based on total tasks processed
            return min(candidates, key=lambda a: a.total_tasks_processed)
        else:
            return candidates[0]

    async def record_task_start(self, agent_id: str) -> bool:
        """Record task start for load tracking."""
        if agent_id not in self._agents:
            return False
        info = self._agents[agent_id]
        info.current_load += 1
        return True

    async def record_task_complete(
        self,
        agent_id: str,
        success: bool = True,
    ) -> bool:
        """Record task completion."""
        if agent_id not in self._agents:
            return False
        info = self._agents[agent_id]
        info.current_load = max(0, info.current_load - 1)
        info.total_tasks_processed += 1
        if not success:
            info.failed_tasks += 1
        return True

    async def get_registry_stats(self) -> dict[str, Any]:
        """Get registry statistics."""
        by_type: dict[str, int] = {}
        by_status: dict[str, int] = {}
        total_load = 0
        total_capacity = 0

        for info in self._agents.values():
            by_type[info.config.agent_type] = by_type.get(info.config.agent_type, 0) + 1
            by_status[info.status.value] = by_status.get(info.status.value, 0) + 1
            total_load += info.current_load
            total_capacity += info.config.max_concurrent_tasks

        return {
            "total_agents": len(self._agents),
            "by_type": by_type,
            "by_status": by_status,
            "total_load": total_load,
            "total_capacity": total_capacity,
            "utilization": total_load / total_capacity if total_capacity > 0 else 0,
        }


# Import json for event handling
import json