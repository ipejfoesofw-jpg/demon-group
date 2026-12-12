"""
InvestigationAgent - Evidence Analysis and Investigation

Performs deep analysis of verification results and evidence:
- Cross-references detection results with threat intelligence
- Timeline reconstruction from evidence chain
- Anomaly detection in media metadata
- Investigation report generation
- Integration with external threat feeds
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from app.agents.base import AnalysisAgent, AgentConfig, Task
from app.agents.message_bus import MessagePriority
from app.agents.registry import AgentCapability
from app.agents.correlation import CorrelationContext
from app.core.logging import get_logger

logger = get_logger("agents.investigation")


@dataclass
class InvestigationFinding:
    """Single finding from an investigation."""
    finding_id: str
    finding_type: str  # "anomaly", "correlation", "threat_match", "timeline_gap"
    severity: str  # "critical", "high", "medium", "low", "info"
    title: str
    description: str
    evidence_ids: list[str]
    confidence: float
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class InvestigationReport:
    """Complete investigation report."""
    report_id: str
    pipeline_id: str
    findings: list[InvestigationFinding]
    summary: str
    risk_score: float  # 0.0 to 1.0
    recommendations: list[str]
    created_at: datetime


class InvestigationAgent(AnalysisAgent):
    """
    Investigation Specialist Agent.

    Performs deep analysis of verification pipeline results.
    Cross-references with threat intelligence and builds investigation reports.
    """

    def __init__(self, config: AgentConfig, message_bus, registry):
        super().__init__(config, message_bus, registry)
        self._threat_intel_cache: dict[str, Any] = {}
        self._investigation_history: list[InvestigationReport] = []

    def get_capabilities(self) -> list[AgentCapability]:
        return [AgentCapability.INVESTIGATION]

    async def on_start(self) -> None:
        """Initialize investigation tools."""
        # Load threat intelligence feeds
        await self._load_threat_intel()
        logger.info("InvestigationAgent initialized", agent_id=self.agent_id)

    async def _load_threat_intel(self) -> None:
        """Load threat intelligence data."""
        # In production, fetch from threat intel APIs
        self._threat_intel_cache = {
            "known_deepfake_tools": ["DeepFaceLab", "FaceSwap", "FirstOrderModel", "Wav2Lip"],
            "known_signatures": {
                "mesonet_artifact": "MesoNet training artifact pattern",
                "xception_grid": "XceptionNet grid artifact",
            },
            "campaign_indicators": {
                "election_2024": {"hashtags": ["#election2024"], "keywords": ["vote", "ballot"]},
            },
        }

    async def analyze(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Perform investigation on pipeline results.

        Args:
            payload: Contains pipeline_id, stage_results, evidence_chain

        Returns:
            Investigation report with findings
        """
        pipeline_id = payload.get("pipeline_id")
        stage_results = payload.get("stage_results", {})
        evidence_chain = payload.get("evidence_chain", {})

        if not pipeline_id:
            raise ValueError("pipeline_id required")

        # Analyze each stage result
        findings = []

        # 1. Check C2PA results for anomalies
        c2pa_result = stage_results.get("c2pa_verification", {})
        findings.extend(await self._analyze_c2pa(c2pa_result, pipeline_id))

        # 2. Check detection results for threats
        detection_result = stage_results.get("ensemble_detection", {})
        findings.extend(await self._analyze_detection(detection_result, pipeline_id))

        # 3. Check evidence chain integrity
        findings.extend(await self._analyze_evidence_chain(evidence_chain, pipeline_id))

        # 4. Cross-reference with threat intelligence
        findings.extend(await self._cross_reference_threat_intel(stage_results, pipeline_id))

        # 5. Build timeline
        findings.extend(await self._build_timeline(stage_results, pipeline_id))

        # Calculate risk score
        risk_score = self._calculate_risk_score(findings)

        # Generate recommendations
        recommendations = self._generate_recommendations(findings)

        # Create report
        report = InvestigationReport(
            report_id=f"INV-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}",
            pipeline_id=pipeline_id,
            findings=findings,
            summary=self._generate_summary(findings),
            risk_score=risk_score,
            recommendations=recommendations,
            created_at=datetime.utcnow(),
        )

        self._investigation_history.append(report)

        logger.info(
            "Investigation completed",
            agent_id=self.agent_id,
            pipeline_id=pipeline_id,
            findings_count=len(findings),
            risk_score=risk_score,
        )

        return {
            "report_id": report.report_id,
            "pipeline_id": report.pipeline_id,
            "findings": [
                {
                    "finding_id": f.finding_id,
                    "finding_type": f.finding_type,
                    "severity": f.severity,
                    "title": f.title,
                    "description": f.description,
                    "confidence": f.confidence,
                }
                for f in report.findings
            ],
            "summary": report.summary,
            "risk_score": report.risk_score,
            "recommendations": report.recommendations,
            "created_at": report.created_at.isoformat(),
        }

    async def _analyze_c2pa(self, result: dict[str, Any], pipeline_id: str) -> list[InvestigationFinding]:
        """Analyze C2PA verification results."""
        findings = []

        if not result.get("verified", False):
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:c2pa:failed",
                finding_type="anomaly",
                severity="high",
                title="C2PA Verification Failed",
                description="Media lacks valid C2PA manifest or signature verification failed",
                evidence_ids=[],
                confidence=0.9,
            ))

        if not result.get("manifest_present", False):
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:c2pa:no_manifest",
                finding_type="anomaly",
                severity="medium",
                title="No C2PA Manifest",
                description="Media does not contain a C2PA manifest - provenance unknown",
                evidence_ids=[],
                confidence=0.95,
            ))

        if not result.get("signature_valid", True):
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:c2pa:invalid_sig",
                finding_type="anomaly",
                severity="critical",
                title="Invalid C2PA Signature",
                description="C2PA manifest signature verification failed - possible tampering",
                evidence_ids=[],
                confidence=0.95,
            ))

        return findings

    async def _analyze_detection(self, result: dict[str, Any], pipeline_id: str) -> list[InvestigationFinding]:
        """Analyze ensemble detection results."""
        findings = []

        label = result.get("label", "uncertain")
        score = result.get("ensemble_score", 0.0)
        consensus = result.get("consensus", False)

        if label == "synthetic" and score > 0.8:
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:detection:synthetic_high",
                finding_type="threat_match",
                severity="critical",
                title="High Confidence Synthetic Media Detected",
                description=f"Ensemble detection score: {score:.2f} - Strong indicators of synthetic generation",
                evidence_ids=[],
                confidence=score,
            ))
        elif label == "synthetic":
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:detection:synthetic",
                finding_type="threat_match",
                severity="high",
                title="Synthetic Media Detected",
                description=f"Ensemble detection score: {score:.2f} - Indicators of synthetic generation",
                evidence_ids=[],
                confidence=score,
            ))

        if not consensus:
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:detection:no_consensus",
                finding_type="anomaly",
                severity="medium",
                title="Model Disagreement",
                description=f"Ensemble models disagree (disagreement: {result.get('disagreement_score', 0):.2f}) - Uncertain result",
                evidence_ids=[],
                confidence=0.7,
            ))

        # Check for specific tool signatures
        model_results = result.get("model_results", [])
        for mr in model_results:
            if mr.get("score", 0) > 0.9:
                model_name = mr.get("model_name", "")
                if "mesonet" in model_name.lower():
                    findings.append(InvestigationFinding(
                        finding_id=f"{pipeline_id}:detection:mesonet",
                        finding_type="threat_match",
                        severity="info",
                        title="MesoNet High Confidence Detection",
                        description="MesoNet model indicates strong synthetic artifacts",
                        evidence_ids=[],
                        confidence=mr.get("confidence", 0.5),
                    ))

        return findings

    async def _analyze_evidence_chain(self, evidence_chain: dict[str, Any], pipeline_id: str) -> list[InvestigationFinding]:
        """Analyze evidence chain integrity."""
        findings = []

        if not evidence_chain.get("merkle_root"):
            findings.append(InvestigationFinding(
                finding_id=f"{pipeline_id}:evidence:no_root",
                finding_type="anomaly",
                severity="high",
                title="Missing Merkle Root",
                description="Evidence chain does not have a Merkle root - integrity unverifiable",
                evidence_ids=[],
                confidence=0.9,
            ))

        return findings

    async def _cross_reference_threat_intel(self, stage_results: dict, pipeline_id: str) -> list[InvestigationFinding]:
        """Cross-reference results with threat intelligence."""
        findings = []

        # Check for known tool signatures in detection results
        detection = stage_results.get("ensemble_detection", {})
        model_results = detection.get("model_results", [])

        for mr in model_results:
            model_name = mr.get("model_name", "").lower()
            if model_name in [t.lower() for t in self._threat_intel_cache.get("known_deepfake_tools", [])]:
                findings.append(InvestigationFinding(
                    finding_id=f"{pipeline_id}:threat:{model_name}",
                    finding_type="threat_match",
                    severity="high",
                    title=f"Known Deepfake Tool Detected: {model_name}",
                    description=f"Detection pattern matches known deepfake tool: {model_name}",
                    evidence_ids=[],
                    confidence=0.8,
                ))

        return findings

    async def _build_timeline(self, stage_results: dict, pipeline_id: str) -> list[InvestigationFinding]:
        """Build timeline from stage results."""
        findings = []

        # Check for timeline gaps
        stages = ["c2pa_verification", "ensemble_detection", "evidence_chain", "attestation"]
        for i, stage in enumerate(stages):
            if stage not in stage_results:
                findings.append(InvestigationFinding(
                    finding_id=f"{pipeline_id}:timeline:missing_{stage}",
                    finding_type="timeline_gap",
                    severity="medium",
                    title=f"Missing Pipeline Stage: {stage}",
                    description=f"Pipeline stage {stage} not found in results",
                    evidence_ids=[],
                    confidence=0.9,
                ))

        return findings

    def _calculate_risk_score(self, findings: list[InvestigationFinding]) -> float:
        """Calculate overall risk score from findings."""
        if not findings:
            return 0.0

        severity_weights = {
            "critical": 1.0,
            "high": 0.7,
            "medium": 0.4,
            "low": 0.2,
            "info": 0.1,
        }

        total_weight = sum(severity_weights.get(f.severity, 0) * f.confidence for f in findings)
        max_possible = len(findings) * 1.0

        return min(total_weight / max_possible if max_possible > 0 else 0.0, 1.0)

    def _generate_recommendations(self, findings: list[InvestigationFinding]) -> list[str]:
        """Generate recommendations based on findings."""
        recommendations = []

        has_critical = any(f.severity == "critical" for f in findings)
        has_synthetic = any(f.finding_type == "threat_match" for f in findings)
        has_no_consensus = any(f.finding_type == "anomaly" and "disagreement" in f.title.lower() for f in findings)

        if has_critical:
            recommendations.append("Immediate manual review required - critical findings detected")

        if has_synthetic:
            recommendations.append("Flag media as synthetic - do not distribute without disclosure")
            recommendations.append("Investigate source and distribution chain")

        if has_no_consensus:
            recommendations.append("Run additional detection models to resolve disagreement")

        if not recommendations:
            recommendations.append("No specific action required - media appears authentic")

        return recommendations

    def _generate_summary(self, findings: list[InvestigationFinding]) -> str:
        """Generate human-readable summary."""
        if not findings:
            return "No significant findings. Media appears authentic with valid provenance."

        critical = sum(1 for f in findings if f.severity == "critical")
        high = sum(1 for f in findings if f.severity == "high")

        if critical > 0:
            return f"CRITICAL: {critical} critical finding(s), {high} high severity finding(s). Media likely synthetic or tampered."
        elif high > 0:
            return f"HIGH RISK: {high} high severity finding(s). Media shows indicators of synthetic generation."
        else:
            return f"INVESTIGATION COMPLETE: {len(findings)} finding(s) - review recommended."

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Handle investigation task."""
        if task.type == "stage:investigation":
            return await self.analyze(task.payload)
        elif task.type == "investigate":
            return await self.analyze(task.payload)
        else:
            raise ValueError(f"Unknown task type: {task.type}")

    async def on_health_check(self) -> dict[str, Any]:
        """Health check for investigation agent."""
        return {
            "status": "healthy",
            "investigations_completed": len(self._investigation_history),
            "threat_intel_loaded": len(self._threat_intel_cache) > 0,
        }