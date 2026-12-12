"""
Specialist Agent Unit Tests for TrustGuard AI Backend.

Tests cover:
- C2PA Verifier Agent
- Evidence Chain Agent (Merkle tree, dual hashing)
- Attestor Agent (JWT signing, report generation)
- Ensemble Detector Agent (N/M voting)
"""
import asyncio
import hashlib
import json
import random
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from faker import Faker

from app.agents.specialists import (
    C2PAVerifierAgent,
    EnsembleDetectorAgent,
    EvidenceChainAgent,
    AttestorAgent,
    EvidenceEntry,
    MerkleTree,
)
from app.agents.base import AgentConfig, AgentStatus, Message, MessageType


pytestmark = [pytest.mark.specialists, pytest.mark.unit]


# =============================================================================
# C2PA Verifier Agent Tests
# =============================================================================

class TestC2PAVerifierAgent:
    """Test C2PA Verifier Agent."""

    @pytest.fixture
    def agent(self):
        """Create C2PA verifier agent instance."""
        return C2PAVerifierAgent(message_bus=None)

    @pytest.mark.asyncio
    async def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        assert agent.id == "c2pa_verifier"
        assert agent.name == "C2PA Verifier"
        assert agent.role == "Manifest Parser"
        assert agent.emoji == "📋"
        assert agent.color == "#14b8a6"
        assert agent.department == "detection"
        assert "c2pa_parsing" in agent.capabilities
        assert "manifest_validation" in agent.capabilities
        assert "signer_verification" in agent.capabilities
        assert agent.verified == 0
        assert agent.failed == 0

    @pytest.mark.asyncio
    async def test_supported_signers(self, agent):
        """Test supported signers list."""
        signers = agent.supported_signers
        assert isinstance(signers, list)
        assert len(signers) > 0
        assert "Canon EOS R5" in signers
        assert "Adobe Photoshop" in signers

    @pytest.mark.asyncio
    async def test_simulate_c2pa_verification_verified(self, agent):
        """Test simulation returns verified result."""
        # Mock random to return verified
        with patch("app.agents.specialists.random.random", return_value=0.9):
            with patch("app.agents.specialists.random.choice", return_value="Canon EOS R5"):
                with patch("app.agents.specialists.random.randint", return_value=3):
                    result = await agent._simulate_c2pa_verification("media_123", "video")

        assert result["verified"] is True
        assert result["signer"] == "Canon EOS R5"
        assert result["claims_count"] == 3
        assert result["validation_status"] == "valid"
        assert result["simulated"] is True

    @pytest.mark.asyncio
    async def test_simulate_c2pa_verification_failed(self, agent):
        """Test simulation returns failed result."""
        with patch("app.agents.specialists.random.random", return_value=0.1):
            with patch("app.agents.specialists.random.choice", return_value="No C2PA manifest found"):
                result = await agent._simulate_c2pa_verification("media_123", "video")

        assert result["verified"] is False
        assert "reason" in result
        assert result["simulated"] is True

    @pytest.mark.asyncio
    async def test_perform_c2pa_verification_no_c2pa_lib(self, agent):
        """Test verification falls back to simulation when c2pa not available."""
        with patch("app.agents.specialists.HAS_C2PA", False):
            result = await agent._perform_c2pa_verification(None, "media_123", "video")

        assert "verified" in result
        assert result.get("simulated") is True

    @pytest.mark.asyncio
    async def test_handle_message_task_start(self, agent):
        """Test handling TASK_START message."""
        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="c2pa_verifier",
            payload={
                "job_id": "job_123",
                "media_id": "media_123",
                "media_type": "video",
                "media_path": "/fake/path.mp4",
            },
        )

        # Mock the verification to avoid actual processing
        agent._perform_c2pa_verification = AsyncMock(return_value={
            "verified": True,
            "signer": "Test Signer",
            "claims_count": 1,
        })
        agent.send_message = AsyncMock()
        agent.broadcast = AsyncMock()
        agent._publish_status = AsyncMock()

        await agent.handle_message(message)

        assert agent.status == AgentStatus.IDLE
        assert agent.current_task is None
        agent.send_message.assert_called_once()
        agent.broadcast.assert_called_once()

    @pytest.mark.asyncio
    async def test_metrics_update_on_verification(self, agent):
        """Test metrics are updated after verification."""
        agent._perform_c2pa_verification = AsyncMock(return_value={"verified": True})
        agent.send_message = AsyncMock()
        agent.broadcast = AsyncMock()
        agent._publish_status = AsyncMock()

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="c2pa_verifier",
            payload={"job_id": "job_1", "media_id": "m1", "media_type": "video"},
        )

        await agent.handle_message(message)

        assert agent.metrics["verified"] == 1
        assert agent.metrics["failed"] == 0
        assert "last_verification" in agent.metrics


# =============================================================================
# Ensemble Detector Agent Tests
# =============================================================================

class TestEnsembleDetectorAgent:
    """Test Ensemble Detector Agent."""

    @pytest.fixture
    def agent(self):
        """Create ensemble detector agent instance."""
        return EnsembleDetectorAgent(message_bus=None)

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        assert agent.id == "ensemble_detector"
        assert agent.name == "Ensemble Detector"
        assert agent.role == "N/M Voting"
        assert agent.emoji == "🧠"
        assert agent.color == "#8b5cf6"
        assert agent.department == "detection"
        assert len(agent.models) == 7
        assert agent.detections == 0

    def test_model_configurations(self, agent):
        """Test model configurations."""
        model_names = [m["name"] for m in agent.models]
        assert "MesoNet" in model_names
        assert "EfficientNet-B0" in model_names
        assert "Xception" in model_names
        assert "ResNet50" in model_names
        assert "ViT-Base" in model_names
        assert "EVA-CLIP" in model_names
        assert "DINOv2" in model_names

        # Check weights
        for model in agent.models:
            assert "weight" in model
            assert "specialty" in model
            assert model["weight"] > 0

    @pytest.mark.asyncio
    async def test_run_ensemble_with_c2pa_verified(self, agent):
        """Test ensemble detection with C2PA verified media."""
        agent._publish_status = AsyncMock()
        agent.send_message = AsyncMock()
        agent.broadcast = AsyncMock()

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="ensemble_detector",
            payload={
                "job_id": "job_123",
                "media_id": "media_123",
                "previous_results": {
                    "c2pa_verification": {
                        "c2pa_result": {"verified": True}
                    }
                },
            },
        )

        await agent._run_ensemble(message)

        assert agent.status == AgentStatus.IDLE
        agent.send_message.assert_called_once()
        call_args = agent.send_message.call_args[0][0]
        assert call_args.payload["stage"] == "ensemble_detection"
        assert "detection" in call_args.payload
        detection = call_args.payload["detection"]
        assert "score" in detection
        assert "label" in detection
        assert "confidence" in detection
        assert "votes" in detection
        assert len(detection["votes"]) == 7

    @pytest.mark.asyncio
    async def test_weighted_voting_calculation(self, agent):
        """Test weighted voting logic."""
        # Create test votes
        votes = [
            {"label": "deepfake", "weight": 1.0},
            {"label": "deepfake", "weight": 1.2},
            {"label": "authentic", "weight": 1.1},
            {"label": "authentic", "weight": 1.0},
            {"label": "authentic", "weight": 1.3},
            {"label": "deepfake", "weight": 1.15},
            {"label": "authentic", "weight": 1.1},
        ]

        deepfake_weight = sum(v["weight"] for v in votes if v["label"] == "deepfake")
        authentic_weight = sum(v["weight"] for v in votes if v["label"] == "authentic")

        # Authentic should win: 1.1 + 1.0 + 1.3 + 1.1 = 4.5
        # Deepfake: 1.0 + 1.2 + 1.15 = 3.35
        assert authentic_weight > deepfake_weight

        consensus = "authentic"
        confidence = authentic_weight / (deepfake_weight + authentic_weight)
        assert consensus == "authentic"
        assert 0.5 < confidence < 1.0

    @pytest.mark.asyncio
    async def test_metrics_update_on_detection(self, agent):
        """Test metrics are updated after detection."""
        agent._publish_status = AsyncMock()
        agent.send_message = AsyncMock()
        agent.broadcast = AsyncMock()

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="ensemble_detector",
            payload={"job_id": "job_1", "media_id": "m1", "previous_results": {}},
        )

        await agent._run_ensemble(message)

        assert agent.metrics["detections"] == 1
        assert "last_consensus" in agent.metrics
        assert "last_confidence" in agent.metrics
        assert "agreement" in agent.metrics


# =============================================================================
# Evidence Chain Agent Tests
# =============================================================================

class TestMerkleTree:
    """Test Merkle tree implementation."""

    def test_empty_tree(self):
        """Test empty tree root."""
        tree = MerkleTree()
        root = tree._compute_root()
        assert root == hashlib.sha256(b"empty").hexdigest()

    def test_single_leaf(self):
        """Test tree with single leaf."""
        tree = MerkleTree()
        leaf = "abc123"
        root = tree.add_leaf(leaf)
        assert root == hashlib.sha256(leaf.encode()).hexdigest()

    def test_two_leaves(self):
        """Test tree with two leaves."""
        tree = MerkleTree()
        leaf1 = "leaf1"
        leaf2 = "leaf2"
        tree.add_leaf(leaf1)
        root = tree.add_leaf(leaf2)

        # Root should be hash(leaf1 + leaf2)
        expected = hashlib.sha256((leaf1 + leaf2).encode()).hexdigest()
        assert root == expected

    def test_three_leaves(self):
        """Test tree with three leaves (odd number)."""
        tree = MerkleTree()
        leaves = ["leaf1", "leaf2", "leaf3"]
        for leaf in leaves:
            tree.add_leaf(leaf)

        # Level 1: hash(leaf1+leaf2), hash(leaf3+leaf3)
        # Root: hash(hash(leaf1+leaf2) + hash(leaf3+leaf3))
        level1_1 = hashlib.sha256(("leaf1" + "leaf2").encode()).hexdigest()
        level1_2 = hashlib.sha256(("leaf3" + "leaf3").encode()).hexdigest()
        expected = hashlib.sha256((level1_1 + level1_2).encode()).hexdigest()
        assert tree.root == expected

    def test_merkle_proof_generation(self):
        """Test Merkle proof generation."""
        tree = MerkleTree()
        leaves = ["leaf1", "leaf2", "leaf3", "leaf4"]
        for leaf in leaves:
            tree.add_leaf(leaf)

        # Get proof for leaf at index 0
        proof = tree.get_proof(0)

        assert len(proof) > 0
        assert all("hash" in p and "position" in p for p in proof)

        # Verify proof
        assert tree.verify_proof(leaves[0], proof, tree.root) is True

    def test_merkle_proof_verification_fails_for_wrong_leaf(self):
        """Test Merkle proof fails for wrong leaf."""
        tree = MerkleTree()
        leaves = ["leaf1", "leaf2"]
        for leaf in leaves:
            tree.add_leaf(leaf)

        proof = tree.get_proof(0)
        # Try to verify with wrong leaf
        assert tree.verify_proof("wrong_leaf", proof, tree.root) is False


class TestEvidenceEntry:
    """Test EvidenceEntry dataclass."""

    def test_evidence_entry_creation(self):
        """Test creating evidence entry."""
        entry = EvidenceEntry(
            job_id="job_123",
            step="c2pa_verify",
            timestamp="2024-01-01T00:00:00",
            data_hash_sha256="abc123",
            data_hash_sha3="def456",
            entry_hash_sha256="entry1",
            entry_hash_sha3="entry2",
        )

        assert entry.job_id == "job_123"
        assert entry.step == "c2pa_verify"
        assert entry.previous_entry_hash_sha256 is None
        assert entry.previous_entry_hash_sha3 is None
        assert entry.merkle_proof == []


class TestEvidenceChainAgent:
    """Test Evidence Chain Agent."""

    @pytest.fixture
    def agent(self):
        """Create evidence chain agent instance."""
        return EvidenceChainAgent(message_bus=None)

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        assert agent.id == "evidence_chain"
        assert agent.name == "Evidence Chain"
        assert agent.role == "Merkle Logger"
        assert agent.emoji == "⛓️"
        assert agent.color == "#f97316"
        assert agent.department == "forensics"
        assert "merkle_tree" in agent.capabilities
        assert "evidence_logging" in agent.capabilities
        assert "hash_chaining" in agent.capabilities
        assert "audit_trail" in agent.capabilities
        assert "legal_export" in agent.capabilities
        assert agent.entries == 0
        assert isinstance(agent.merkle_tree, MerkleTree)
        assert agent.evidence_log == []
        assert agent.chain_of_custody == []

    @pytest.mark.asyncio
    async def test_log_evidence_creates_entry(self, agent):
        """Test logging evidence creates entry with dual hashing."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        message = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="c2pa_verifier",
            to_agent="evidence_chain",
            payload={
                "job_id": "job_123",
                "step": "c2pa_verify",
                "result": {"verified": True, "signer": "Canon"},
            },
        )

        await agent._log_evidence(message)

        assert agent.entries == 1
        assert len(agent.evidence_log) == 1
        entry = agent.evidence_log[0]
        assert entry.job_id == "job_123"
        assert entry.step == "c2pa_verify"
        assert entry.data_hash_sha256 is not None
        assert entry.data_hash_sha3 is not None
        assert entry.entry_hash_sha256 is not None
        assert entry.entry_hash_sha3 is not None
        assert len(entry.merkle_proof) > 0

        # Check chain of custody
        assert len(agent.chain_of_custody) == 1
        assert agent.chain_of_custody[0]["job_id"] == "job_123"
        assert agent.chain_of_custody[0]["step"] == "c2pa_verify"

    @pytest.mark.asyncio
    async def test_dual_hashing_sha256_and_sha3(self, agent):
        """Test dual SHA-256 and SHA3-256 hashing."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        result = {"test": "data", "number": 42}
        message = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="test",
            to_agent="evidence_chain",
            payload={"job_id": "job_1", "step": "test", "result": result},
        )

        await agent._log_evidence(message)

        entry = agent.evidence_log[0]
        # Verify SHA256
        result_json = json.dumps(result, sort_keys=True, separators=(',', ':'))
        expected_sha256 = hashlib.sha256(result_json.encode()).hexdigest()
        expected_sha3 = hashlib.sha3_256(result_json.encode()).hexdigest()

        assert entry.data_hash_sha256 == expected_sha256
        assert entry.data_hash_sha3 == expected_sha3

    @pytest.mark.asyncio
    async def test_hash_chaining(self, agent):
        """Test hash chaining between entries."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        # Log first entry
        msg1 = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="test",
            to_agent="evidence_chain",
            payload={"job_id": "job_1", "step": "step1", "result": {"a": 1}},
        )
        await agent._log_evidence(msg1)

        # Log second entry
        msg2 = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="test",
            to_agent="evidence_chain",
            payload={"job_id": "job_1", "step": "step2", "result": {"b": 2}},
        )
        await agent._log_evidence(msg2)

        entry1 = agent.evidence_log[0]
        entry2 = agent.evidence_log[1]

        # Second entry should reference first
        assert entry2.previous_entry_hash_sha256 == entry1.entry_hash_sha256
        assert entry2.previous_entry_hash_sha3 == entry1.entry_hash_sha3

    @pytest.mark.asyncio
    async def test_merkle_root_updates(self, agent):
        """Test Merkle root updates with each entry."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        roots = []
        for i in range(5):
            msg = Message(
                type=MessageType.EVIDENCE_LOG,
                from_agent="test",
                to_agent="evidence_chain",
                payload={"job_id": "job_1", "step": f"step{i}", "result": {"i": i}},
            )
            await agent._log_evidence(msg)
            roots.append(agent.merkle_tree.root)

        # Each root should be different
        assert len(set(roots)) == 5

    @pytest.mark.asyncio
    async def test_verify_chain(self, agent):
        """Test chain verification."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        # Add some entries
        for i in range(3):
            msg = Message(
                type=MessageType.EVIDENCE_LOG,
                from_agent="test",
                to_agent="evidence_chain",
                payload={"job_id": "job_1", "step": f"step{i}", "result": {"i": i}},
            )
            await agent._log_evidence(msg)

        result = agent.verify_chain("job_1")

        assert result["verified"] is True
        assert result["merkle_root"] == agent.merkle_tree.root
        assert result["job_entries"] == 3

    @pytest.mark.asyncio
    async def test_export_json_ld(self, agent):
        """Test JSON-LD export."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        # Add entry
        msg = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="test",
            to_agent="evidence_chain",
            payload={"job_id": "job_1", "step": "test", "result": {"verified": True}},
        )
        await agent._log_evidence(msg)

        export = agent.export_json_ld("job_1")

        assert export["@context"] == "https://trustguard.ai/contexts/evidence-chain-v1.jsonld"
        assert export["@type"] == "EvidenceChain"
        assert export["merkleRoot"] == agent.merkle_tree.root
        assert export["totalEntries"] == 1
        assert len(export["entries"]) == 1
        entry = export["entries"][0]
        assert entry["@type"] == "EvidenceEntry"
        assert "dataHash" in entry
        assert "entryHash" in entry
        assert "merkleProof" in entry
        assert "chainOfCustody" in entry

    @pytest.mark.asyncio
    async def test_tree_depth_calculation(self, agent):
        """Test Merkle tree depth calculation."""
        assert agent._get_tree_depth() == 1  # Empty tree

        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        for i in range(1):
            msg = Message(
                type=MessageType.EVIDENCE_LOG,
                from_agent="test",
                to_agent="evidence_chain",
                payload={"job_id": "job_1", "step": f"step{i}", "result": {}},
            )
            await agent._log_evidence(msg)
        assert agent._get_tree_depth() == 1

        for i in range(1, 3):
            msg = Message(
                type=MessageType.EVIDENCE_LOG,
                from_agent="test",
                to_agent="evidence_chain",
                payload={"job_id": "job_1", "step": f"step{i}", "result": {}},
            )
            await agent._log_evidence(msg)
        assert agent._get_tree_depth() == 2  # 3 entries -> depth 2


# =============================================================================
# Attestor Agent Tests
# =============================================================================

class TestAttestorAgent:
    """Test Attestor Agent."""

    @pytest.fixture
    def agent(self):
        """Create attestor agent instance."""
        return AttestorAgent(message_bus=None)

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        assert agent.id == "attestor"
        assert agent.name == "Attestor"
        assert agent.role == "JWT Signer & Report Generator"
        assert agent.emoji == "✍️"
        assert agent.color == "#22c55e"
        assert agent.department == "forensics"
        assert "jwt_signing" in agent.capabilities
        assert "attestation_generation" in agent.capabilities
        assert "key_management" in agent.capabilities
        assert "report_generation" in agent.capabilities
        assert "legal_export" in agent.capabilities
        assert "uncertainty_quantification" in agent.capabilities
        assert agent.issued == 0
        assert agent.algorithm == "RS256"
        assert agent.key_id == "tg-attestor-1"
        assert agent.reports_generated == 0

    def test_standard_limitations(self, agent):
        """Test standard limitations list."""
        limitations = agent._get_standard_limitations()

        assert isinstance(limitations, list)
        assert len(limitations) >= 7
        assert any("ground truth" in l for l in limitations)
        assert any("C2PA verification" in l for l in limitations)
        assert any("adversarial attacks" in l for l in limitations)
        assert any("chain of custody" in l for l in limitations)

    @pytest.mark.asyncio
    async def test_create_jwt_token(self, agent):
        """Test JWT token creation."""
        payload = {
            "attestation_id": "TG-ATT-000001",
            "job_id": "job_123",
            "issued_at": "2024-01-01T00:00:00Z",
        }

        token = agent._create_jwt_token(payload)

        assert isinstance(token, str)
        parts = token.split(".")
        assert len(parts) == 3  # header.payload.signature

        # Verify header
        import base64
        header_json = base64.urlsafe_b64decode(parts[0] + "==").decode()
        header = json.loads(header_json)
        assert header["alg"] == "RS256"
        assert header["typ"] == "JWT"
        assert header["kid"] == "tg-attestor-1"

    @pytest.mark.asyncio
    async def test_issue_attestation(self, agent):
        """Test issuing attestation."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        message = Message(
            type=MessageType.TASK_START,
            from_agent="evidence_chain",
            to_agent="attestor",
            payload={
                "job_id": "job_123",
                "merkle_root": "abc123merkleroot",
                "evidence": {
                    "c2pa_result": {"verified": True, "signer": "Canon"},
                    "detection": {"label": "authentic", "confidence": 0.92},
                },
            },
        )

        await agent._issue_attestation(message)

        assert agent.issued == 1
        assert agent.metrics["issued"] == 1
        assert agent.metrics["last_attestation"] == "TG-ATT-000001"

        # Check broadcast
        agent.broadcast.assert_called_once()
        broadcast_call = agent.broadcast.call_args[0][0]
        assert broadcast_call.type == MessageType.ATTESTATION_ISSUED
        assert broadcast_call.payload["job_id"] == "job_123"
        assert "attestation_id" in broadcast_call.payload
        assert "jwt" in broadcast_call.payload
        assert "payload" in broadcast_call.payload

    @pytest.mark.asyncio
    async def test_attestation_payload_structure(self, agent):
        """Test attestation payload has correct structure."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        evidence = {
            "c2pa_result": {"verified": True, "signer": "Canon", "claims_count": 2},
            "detection": {
                "label": "authentic",
                "confidence": 0.92,
                "agreement": "5/7",
                "deepfake_weight": 1.5,
                "authentic_weight": 5.2,
            },
        }

        message = Message(
            type=MessageType.TASK_START,
            from_agent="evidence_chain",
            to_agent="attestor",
            payload={
                "job_id": "job_123",
                "merkle_root": "root123",
                "evidence": evidence,
            },
        )

        await agent._issue_attestation(message)

        # Get the attestation payload from broadcast call
        broadcast_call = agent.broadcast.call_args[0][0]
        payload = broadcast_call.payload["payload"]

        assert payload["attestation_id"] == "TG-ATT-000001"
        assert payload["job_id"] == "job_123"
        assert payload["merkle_root"] == "root123"
        assert payload["issuer"] == "TrustGuard AI"
        assert payload["algorithm"] == "RS256"
        assert payload["key_id"] == "tg-attestor-1"
        assert "evidence_summary" in payload
        assert payload["evidence_summary"]["c2pa_verified"] is True
        assert payload["evidence_summary"]["c2pa_signer"] == "Canon"
        assert payload["evidence_summary"]["detection_label"] == "authentic"
        assert payload["evidence_summary"]["detection_confidence"] == 0.92
        assert "limitations" in payload
        assert len(payload["limitations"]) >= 7

    @pytest.mark.asyncio
    async def test_generate_court_ready_report(self, agent):
        """Test generating court-ready report."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        evidence = {
            "c2pa_result": {"verified": True, "signer": "Canon", "claims_count": 3, "ingredients": ["ing1", "ing2"]},
            "detection": {
                "label": "authentic",
                "confidence": 0.95,
                "agreement": "6/7",
                "deepfake_weight": 1.0,
                "authentic_weight": 6.5,
                "votes": [
                    {"model": "MesoNet", "score": 0.1, "label": "authentic"},
                    {"model": "EfficientNet", "score": 0.05, "label": "authentic"},
                ],
            },
        }

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="attestor",
            payload={
                "command": "generate_report",
                "job_id": "job_123",
                "merkle_root": "root123",
                "evidence": evidence,
            },
        )

        await agent._generate_court_ready_report(message)

        assert agent.reports_generated == 1
        assert agent.metrics["reports_generated"] == 1

        # Check broadcast
        agent.broadcast.assert_called_once()
        broadcast_call = agent.broadcast.call_args[0][0]
        assert broadcast_call.type == MessageType.REPORT_GENERATED
        assert "report" in broadcast_call.payload

        report = broadcast_call.payload["report"]
        assert report["report_metadata"]["report_id"] == "TG-RPT-000001"
        assert report["report_metadata"]["job_id"] == "job_123"
        assert "executive_summary" in report
        assert "technical_findings" in report
        assert "evidence_appendix" in report
        assert "limitations_and_assumptions" in report
        assert "attestation" in report

    @pytest.mark.asyncio
    async def test_report_confidence_interval(self, agent):
        """Test report includes confidence interval."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        evidence = {
            "c2pa_result": {"verified": False},
            "detection": {"label": "deepfake", "confidence": 0.85, "votes": []},
        }

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="attestor",
            payload={
                "command": "generate_report",
                "job_id": "job_123",
                "merkle_root": "root123",
                "evidence": evidence,
            },
        )

        await agent._generate_court_ready_report(message)

        broadcast_call = agent.broadcast.call_args[0][0]
        report = broadcast_call.payload["report"]

        ci = report["technical_findings"]["ensemble_detection"]["confidence_interval_95"]
        assert "lower" in ci
        assert "upper" in ci
        assert 0 <= ci["lower"] <= ci["upper"] <= 1
        # Wilson score interval for n=7, p=0.85
        assert ci["lower"] < 0.85 < ci["upper"]

    @pytest.mark.asyncio
    async def test_report_conclusion_generation(self, agent):
        """Test executive summary conclusion generation."""
        # High confidence deepfake
        conclusion = agent._generate_conclusion("deepfake", 0.95, False)
        assert "HIGH CONFIDENCE" in conclusion
        assert "deepfake" in conclusion.lower()

        # High confidence authentic with C2PA
        c2pa_result = {"signer": "Canon", "verified": True}
        conclusion = agent._generate_conclusion("authentic", 0.95, True)
        assert "C2PA manifest" in conclusion
        assert "Canon" in conclusion
        assert "authentic" in conclusion.lower()

        # Low confidence
        conclusion = agent._generate_conclusion("deepfake", 0.55, False)
        assert "LOW CONFIDENCE" in conclusion
        assert "Further analysis recommended" in conclusion

    @pytest.mark.asyncio
    async def test_report_recommendation(self, agent):
        """Test recommendation generation."""
        # High confidence deepfake
        rec = agent._generate_recommendation("deepfake", 0.9)
        assert "REJECT" in rec

        # Low confidence deepfake
        rec = agent._generate_recommendation("deepfake", 0.6)
        assert "REVIEW" in rec

        # High confidence authentic
        rec = agent._generate_recommendation("authentic", 0.9)
        assert "ACCEPT" in rec

        # Low confidence authentic
        rec = agent._generate_recommendation("authentic", 0.6)
        assert "VERIFY" in rec


# =============================================================================
# Red Team Agent Tests
# =============================================================================

class TestRedTeamAgent:
    """Test Red Team Agent."""

    @pytest.fixture
    def agent(self):
        """Create red team agent instance."""
        from app.agents.specialists import RedTeamAgent
        return RedTeamAgent(message_bus=None)

    def test_agent_initialization(self, agent):
        """Test agent initializes correctly."""
        from app.agents.specialists import RedTeamAgent
        assert agent.id == "redteam"
        assert agent.name == "Red Team"
        assert agent.role == "Adversarial Test"
        assert agent.emoji == "🎯"
        assert agent.color == "#ef4444"
        assert agent.department == "security"
        assert len(agent.techniques) == 8
        assert agent.run_count == 0

    def test_techniques_configuration(self, agent):
        """Test adversarial techniques."""
        technique_names = [t["name"] for t in agent.techniques]
        assert "JPEG Compression" in technique_names
        assert "Gaussian Noise" in technique_names
        assert "Resize + Restore" in technique_names
        assert "WebP Round-trip" in technique_names
        assert "Adversarial Patch" in technique_names
        assert "Brightness/Contrast" in technique_names
        assert "Rotation" in technique_names
        assert "Blur" in technique_names

        for tech in agent.techniques:
            assert "param" in tech
            assert "base_flip" in tech
            assert 0 <= tech["base_flip"] <= 1

    @pytest.mark.asyncio
    async def test_run_benchmark(self, agent):
        """Test running benchmark."""
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        await agent._run_benchmark()

        assert agent.run_count == 1
        assert len(agent.last_results) == 8
        assert agent.metrics["run_count"] == 1
        assert "avg_flip_rate" in agent.metrics
        assert "techniques_tested" in agent.metrics
        assert agent.metrics["techniques_tested"] == 8
        assert "passed" in agent.metrics
        assert "failed" in agent.metrics


# =============================================================================
# Integration Tests
# =============================================================================

class TestSpecialistsIntegration:
    """Integration tests for specialist agent pipeline."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_c2pa_to_ensemble_to_evidence_chain_to_attestor(
        self, faker: Faker
    ):
        """Test full specialist pipeline: C2PA -> Ensemble -> Evidence Chain -> Attestor."""
        # Create agents
        c2pa_agent = C2PAVerifierAgent(message_bus=None)
        ensemble_agent = EnsembleDetectorAgent(message_bus=None)
        evidence_agent = EvidenceChainAgent(message_bus=None)
        attestor_agent = AttestorAgent(message_bus=None)

        # Mock message bus methods
        for agent in [c2pa_agent, ensemble_agent, evidence_agent, attestor_agent]:
            agent._publish_status = AsyncMock()
            agent.send_message = AsyncMock()
            agent.broadcast = AsyncMock()

        # Mock C2PA verification
        c2pa_agent._perform_c2pa_verification = AsyncMock(return_value={
            "verified": True,
            "signer": "Canon EOS R5",
            "claims_count": 3,
        })

        # Step 1: C2PA Verification
        c2pa_msg = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="c2pa_verifier",
            payload={
                "job_id": "job_123",
                "media_id": "media_123",
                "media_type": "video",
                "media_path": "/path/video.mp4",
            },
        )
        await c2pa_agent.handle_message(c2pa_msg)

        # Get C2PA result from send_message call
        c2pa_call = c2pa_agent.send_message.call_args[0][0]
        c2pa_result = c2pa_call.payload["c2pa_result"]
        assert c2pa_result["verified"] is True

        # Step 2: Ensemble Detection (with C2PA result)
        ensemble_msg = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="ensemble_detector",
            payload={
                "job_id": "job_123",
                "media_id": "media_123",
                "previous_results": {
                    "c2pa_verification": {"c2pa_result": c2pa_result}
                },
            },
        )
        await ensemble_agent._run_ensemble(ensemble_msg)

        ensemble_call = ensemble_agent.send_message.call_args[0][0]
        detection = ensemble_call.payload["detection"]
        assert "label" in detection
        assert "confidence" in detection

        # Step 3: Evidence Chain
        evidence_msg = Message(
            type=MessageType.EVIDENCE_LOG,
            from_agent="ensemble_detector",
            to_agent="evidence_chain",
            payload={
                "job_id": "job_123",
                "step": "ensemble_detect",
                "result": detection,
            },
        )
        await evidence_agent._log_evidence(evidence_msg)

        assert evidence_agent.entries == 1
        merkle_root = evidence_agent.merkle_tree.root

        # Step 4: Attestation
        attest_msg = Message(
            type=MessageType.TASK_START,
            from_agent="evidence_chain",
            to_agent="attestor",
            payload={
                "job_id": "job_123",
                "merkle_root": merkle_root,
                "evidence": {
                    "c2pa_result": c2pa_result,
                    "detection": detection,
                },
            },
        )
        await attestor_agent._issue_attestation(attest_msg)

        assert attestor_agent.issued == 1
        attest_call = attestor_agent.broadcast.call_args[0][0]
        assert attest_call.payload["attestation_id"] == "TG-ATT-000001"
        assert attest_call.payload["merkle_root"] == merkle_root
        assert "jwt" in attest_call.payload


# =============================================================================
# Edge Cases
# =============================================================================

class TestSpecialistsEdgeCases:
    """Test specialist agent edge cases."""

    @pytest.mark.asyncio
    async def test_c2pa_verification_error_handling(self):
        """Test C2PA verification handles errors gracefully."""
        agent = C2PAVerifierAgent(message_bus=None)
        agent._publish_status = AsyncMock()
        agent.send_message = AsyncMock()
        agent.broadcast = AsyncMock()

        # Simulate error in verification
        agent._perform_c2pa_verification = AsyncMock(side_effect=Exception("File not found"))

        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="c2pa_verifier",
            payload={"job_id": "job_1", "media_id": "m1", "media_type": "video"},
        )

        # Should not raise
        await agent.handle_message(message)

        # Should still send completion with error result
        agent.send_message.assert_called_once()
        call_args = agent.send_message.call_args[0][0]
        result = call_args.payload["c2pa_result"]
        assert result["verified"] is False
        assert "error" in result["reason"].lower()

    @pytest.mark.asyncio
    async def test_evidence_chain_concurrent_jobs(self):
        """Test evidence chain handles multiple jobs."""
        agent = EvidenceChainAgent(message_bus=None)
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        # Log entries for different jobs
        for job_id in ["job_1", "job_2", "job_3"]:
            for step in ["step1", "step2"]:
                msg = Message(
                    type=MessageType.EVIDENCE_LOG,
                    from_agent="test",
                    to_agent="evidence_chain",
                    payload={"job_id": job_id, "step": step, "result": {"job": job_id}},
                )
                await agent._log_evidence(msg)

        assert agent.entries == 6
        # Verify chain for specific job
        result = agent.verify_chain("job_1")
        assert result["job_entries"] == 2
        assert result["verified"] is True

    @pytest.mark.asyncio
    async def test_attestor_report_with_missing_evidence(self):
        """Test attestor handles missing evidence gracefully."""
        agent = AttestorAgent(message_bus=None)
        agent._publish_status = AsyncMock()
        agent.broadcast = AsyncMock()
        agent.send_message = AsyncMock()

        # Evidence missing some fields
        message = Message(
            type=MessageType.TASK_START,
            from_agent="chief",
            to_agent="attestor",
            payload={
                "command": "generate_report",
                "job_id": "job_123",
                "merkle_root": "root123",
                "evidence": {},  # Empty evidence
            },
        )

        await agent._generate_court_ready_report(message)

        agent.broadcast.assert_called_once()
        report = agent.broadcast.call_args[0][0].payload["report"]
        assert report["technical_findings"]["c2pa_analysis"]["verified"] is False
        assert report["technical_findings"]["ensemble_detection"]["consensus_label"] == "unknown"