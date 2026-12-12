#!/usr/bin/env python3
"""
Agent Runtime Startup Script

Initializes and starts all DEMON GROUP agents:
- MessageBus (Redis Streams)
- AgentRegistry
- ChiefAgent (pipeline orchestrator)
- 8 Specialist Agents

Called by:
- docker-compose.yml (as entrypoint for agent service)
- Manual execution: python -m backend.scripts.start_agents
- Systemd service for production deployment

No existing file serves this purpose - this is the first implementation of the agent runtime startup script.

Data schemas read/written:
- Reads: settings.REDIS_URL from app.core.config, AgentConfig from registry
- Writes: Agent registrations to Redis (agents:registry), messages to streams
- Serializes: AgentConfig, AgentInfo, Message, CorrelationContext to JSON

User's verbatim instruction: "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14" and "continue no stop" to implement the agent runtime.
"""

import asyncio
import signal
import sys
import uuid
from contextlib import asynccontextmanager

import redis.asyncio as redis

from app.agents import (
    BaseAgent,
    AgentConfig,
    AgentStatus,
    MessageBus,
    AgentMessageBus,
    AgentRegistry,
    StreamConfig,
    ChiefAgent,
    CorrelationContext,
)
from app.agents.specialists import (
    C2PAVerifierAgent,
    EnsembleDetectorAgent,
    EvidenceChainAgent,
    AttestorAgent,
    RedTeamAgent,
    InvestigationAgent,
    MarketingAgent,
    BoardroomAgent,
)
from app.agents.registry import AgentCapability
from app.core.config import settings
from app.core.logging import get_logger, setup_logging

logger = get_logger("scripts.start_agents")


class AgentRuntime:
    """Manages the complete agent runtime lifecycle."""

    def __init__(self):
        self.redis_client: redis.Redis | None = None
        self.message_bus: AgentMessageBus | None = None
        self.registry: AgentRegistry | None = None
        self.agents: list[BaseAgent] = []
        self._shutdown_event = asyncio.Event()

    async def initialize(self) -> None:
        """Initialize all runtime components."""
        logger.info("Initializing agent runtime...")

        # Connect to Redis
        self.redis_client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

        # Test connection
        await self.redis_client.ping()
        logger.info("Redis connection established")

        # Initialize MessageBus
        self.message_bus = AgentMessageBus(
            redis_client=self.redis_client,
            default_stream="agents:messages",
            default_consumer_group="agents",
            consumer_name=f"runtime-{uuid.uuid4().hex[:8]}",
        )

        # Register streams for each agent type
        agent_streams = [
            "agents:messages",
            "agents:c2pa_verifier",
            "agents:ensemble_detector",
            "agents:evidence_chain",
            "agents:attestor",
            "agents:red_team",
            "agents:investigation",
            "agents:marketing",
            "agents:boardroom",
            "agents:chief",
        ]

        for stream_name in agent_streams:
            self.message_bus.register_stream(StreamConfig(
                name=stream_name,
                consumer_group="agents",
                consumer_name=f"consumer-{uuid.uuid4().hex[:8]}",
            ))

        await self.message_bus.initialize()
        logger.info("MessageBus initialized")

        # Initialize AgentRegistry
        self.registry = AgentRegistry(
            redis_client=self.redis_client,
            registry_key="agents:registry",
            health_check_interval=10,
        )

        await self.registry.initialize()
        await self.registry.start()
        logger.info("AgentRegistry initialized")

        # Create and register all agents
        await self._create_agents()

        logger.info("Agent runtime initialized", agent_count=len(self.agents))

    async def _create_agents(self) -> None:
        """Create and configure all agents."""

        # Chief Agent (orchestrator)
        chief_config = AgentConfig(
            agent_id="chief-001",
            agent_type="chief",
            name="Chief Orchestrator",
            capabilities=[AgentCapability.CHIEF_ORCHESTRATION],
            metadata={"description": "Pipeline orchestrator for verification pipeline"},
            max_concurrent_tasks=5,
            heartbeat_interval=30,
        )
        chief_agent = ChiefAgent(chief_config, self.message_bus, self.registry)
        self.agents.append(chief_agent)

        # Specialist Agents
        specialist_configs = [
            # C2PA Verifier
            ("c2pa-verifier-001", "c2pa_verifier", "C2PA Verifier",
             [AgentCapability.C2PA_VERIFICATION],
             C2PAVerifierAgent),

            # Ensemble Detector
            ("ensemble-detector-001", "ensemble_detector", "Ensemble Detector",
             [AgentCapability.ENSEMBLE_DETECTION],
             EnsembleDetectorAgent),

            # Evidence Chain
            ("evidence-chain-001", "evidence_chain", "Evidence Chain Builder",
             [AgentCapability.EVIDENCE_CHAIN],
             EvidenceChainAgent),

            # Attestor
            ("attestor-001", "attestor", "Attestor",
             [AgentCapability.ATTESTATION],
             AttestorAgent),

            # Red Team
            ("red-team-001", "red_team", "Red Team",
             [AgentCapability.RED_TEAM],
             RedTeamAgent),

            # Investigation
            ("investigation-001", "investigation", "Investigation Analyst",
             [AgentCapability.INVESTIGATION],
             InvestigationAgent),

            # Marketing
            ("marketing-001", "marketing", "Marketing Agent",
             [AgentCapability.MARKETING],
             MarketingAgent),

            # Boardroom
            ("boardroom-001", "boardroom", "Boardroom Facilitator",
             [AgentCapability.BOARDROOM],
             BoardroomAgent),
        ]

        for agent_id, agent_type, name, capabilities, agent_class in specialist_configs:
            config = AgentConfig(
                agent_id=agent_id,
                agent_type=agent_type,
                name=name,
                capabilities=capabilities,
                metadata={"description": f"{name} specialist agent"},
                max_concurrent_tasks=10,
                heartbeat_interval=30,
            )
            agent = agent_class(config, self.message_bus, self.registry)
            self.agents.append(agent)

    async def start(self) -> None:
        """Start all agents."""
        logger.info("Starting all agents...")

        for agent in self.agents:
            try:
                await agent.start()
                logger.info("Agent started", agent_id=agent.agent_id, name=agent.config.name)
            except Exception as e:
                logger.error("Failed to start agent", agent_id=agent.agent_id, error=str(e))
                raise

        # Start message bus consumption
        await self.message_bus.start_consuming()

        logger.info("All agents started successfully")

    async def stop(self) -> None:
        """Stop all agents gracefully."""
        logger.info("Stopping all agents...")

        # Stop message bus consumption
        await self.message_bus.stop_consuming()

        # Stop agents in reverse order
        for agent in reversed(self.agents):
            try:
                await agent.stop()
                logger.info("Agent stopped", agent_id=agent.agent_id)
            except Exception as e:
                logger.error("Error stopping agent", agent_id=agent.agent_id, error=str(e))

        # Stop registry
        if self.registry:
            await self.registry.stop()

        # Close Redis connection
        if self.redis_client:
            await self.redis_client.close()

        logger.info("All agents stopped")

    async def run(self) -> None:
        """Run the agent runtime until shutdown."""
        await self.initialize()
        await self.start()

        logger.info("Agent runtime running. Press Ctrl+C to stop.")

        # Wait for shutdown signal
        await self._shutdown_event.wait()

        await self.stop()

    def signal_shutdown(self) -> None:
        """Signal shutdown."""
        self._shutdown_event.set()


async def main():
    """Main entry point."""
    # Setup logging
    setup_logging()

    runtime = AgentRuntime()

    # Handle shutdown signals
    def handle_signal():
        logger.info("Shutdown signal received")
        runtime.signal_shutdown()

    loop = asyncio.get_event_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, handle_signal)
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            pass

    try:
        await runtime.run()
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error("Runtime error", error=str(e))
        raise
    finally:
        logger.info("Agent runtime shutdown complete")


if __name__ == "__main__":
    asyncio.run(main())