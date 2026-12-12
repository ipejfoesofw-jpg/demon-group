"""
DEMON GROUP Agent Runtime Package

This package provides the core agent runtime infrastructure:
- MessageBus: Redis Streams-based message bus with consumer groups
- AgentRegistry: Agent discovery, registration, and health monitoring
- BaseAgent: Abstract base class for all agents
- ChiefAgent: Pipeline orchestrator for the verification pipeline
- Specialist Agents: 8 specialized agents for different security functions
"""

from app.agents.base import BaseAgent, AgentConfig, AgentStatus
from app.agents.message_bus import MessageBus, AgentMessageBus, Message, StreamConfig, MessagePriority
from app.agents.registry import AgentRegistry, AgentInfo, AgentCapability
from app.agents.correlation import CorrelationContext, get_correlation_id, set_correlation_id, correlation_context
from app.agents.chief import ChiefAgent, PipelineStage, PipelineResult, PipelineStatus, PipelineStageResult

__all__ = [
    "BaseAgent",
    "AgentConfig",
    "AgentStatus",
    "MessageBus",
    "AgentMessageBus",
    "Message",
    "StreamConfig",
    "MessagePriority",
    "AgentRegistry",
    "AgentInfo",
    "AgentCapability",
    "CorrelationContext",
    "get_correlation_id",
    "set_correlation_id",
    "correlation_context",
    "ChiefAgent",
    "PipelineStage",
    "PipelineResult",
    "PipelineStatus",
    "PipelineStageResult",
]