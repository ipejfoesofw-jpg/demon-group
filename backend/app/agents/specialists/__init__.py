"""
Specialist Agents Package

Contains the 8 specialized agents for the DEMON GROUP verification pipeline:
- C2PAVerifierAgent: Media provenance verification via C2PA
- EnsembleDetectorAgent: Multi-model detection ensemble
- EvidenceChainAgent: Merkle tree evidence chain building
- AttestorAgent: JWT signed attestation reports
- RedTeamAgent: Adversarial testing and benchmarking
- InvestigationAgent: Evidence analysis and investigation
- MarketingAgent: Marketing content and campaign generation
- BoardroomAgent: Human-in-the-loop decision support

Called by:
- backend/app/agents/__init__.py - exports all specialist agents
- backend/scripts/start_agents.py (to be created) - starts all specialist agents
- backend/app/agents/chief.py - ChiefAgent selects and coordinates specialists

No existing file serves this purpose - this is the first implementation of the specialist agents package.

Data schemas read/written:
- Reads: AgentConfig from registry, Task from MessageBus, CorrelationContext from headers
- Writes: Task results to MessageBus, metrics to logging, health to registry
- Serializes: Verification results, detection scores, evidence chains, attestations

User's verbatim instruction: "MASTER PROMPT: Build a DEMON GROUP Autonomous AI Bug Bounty Division... Part 14: Produce DEPENDENCY-AUDIT.md per MASTER PROMPT Part 14" and "continue no stop" to implement the agent runtime.
"""

from app.agents.specialists.c2pa_verifier import C2PAVerifierAgent
from app.agents.specialists.ensemble_detector import EnsembleDetectorAgent
from app.agents.specialists.evidence_chain import EvidenceChainAgent
from app.agents.specialists.attestor import AttestorAgent
from app.agents.specialists.red_team import RedTeamAgent
from app.agents.specialists.investigation import InvestigationAgent
from app.agents.specialists.marketing import MarketingAgent
from app.agents.specialists.boardroom import BoardroomAgent

__all__ = [
    "C2PAVerifierAgent",
    "EnsembleDetectorAgent",
    "EvidenceChainAgent",
    "AttestorAgent",
    "RedTeamAgent",
    "InvestigationAgent",
    "MarketingAgent",
    "BoardroomAgent",
]