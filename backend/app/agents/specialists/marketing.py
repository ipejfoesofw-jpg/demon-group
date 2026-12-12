"""
MarketingAgent - Marketing Content and Campaign Generation

Generates marketing content for verification results and platform promotion:
- Campaign planning and execution
- Content generation (blog posts, social media, videos)
- SEO optimization
- Audience targeting
- Performance analytics
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from app.agents.base import BaseAgent, AgentConfig, Task
from app.agents.message_bus import MessagePriority
from app.agents.registry import AgentCapability
from app.agents.correlation import CorrelationContext
from app.core.logging import get_logger

logger = get_logger("agents.marketing")


@dataclass
class MarketingContent:
    """Generated marketing content."""
    content_id: str
    content_type: str  # "blog", "social", "video_script", "email", "press_release"
    title: str
    body: str
    target_audience: str
    keywords: list[str]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Campaign:
    """Marketing campaign."""
    campaign_id: str
    name: str
    objective: str
    target_audience: str
    channels: list[str]
    content_plan: list[MarketingContent]
    status: str
    created_at: datetime


class MarketingAgent(BaseAgent):
    """
    Marketing Specialist Agent.

    Generates marketing content and manages campaigns for the platform.
    Creates content from verification results and platform updates.
    """

    def __init__(self, config: AgentConfig, message_bus, registry):
        super().__init__(config, message_bus, registry)
        self._campaigns: dict[str, Campaign] = {}
        self._content_templates: dict[str, str] = {}
        self._load_templates()

    def get_capabilities(self) -> list[AgentCapability]:
        return [AgentCapability.MARKETING]

    def _load_templates(self) -> None:
        """Load content templates."""
        self._content_templates = {
            "verification_announcement": """
# {title}

{introduction}

## Verification Results

**Media:** {media_description}
**Verdict:** {verdict}
**Confidence:** {confidence}%

## Key Findings

{findings}

## Technical Details

{technical_details}

## About TrustGuard AI

{boilerplate}
""",
            "social_post": """
{headline}

{key_statistic}

{call_to_action}

#TrustGuardAI #DeepfakeDetection #MediaVerification {hashtags}
""",
            "case_study": """
# Case Study: {title}

## Challenge
{challenge}

## Solution
{solution}

## Results
{results}

## Verification Process
{verification_process}

## Conclusion
{conclusion}
""",
        }

    async def on_start(self) -> None:
        """Initialize marketing agent."""
        logger.info("MarketingAgent initialized", agent_id=self.agent_id)

    async def analyze(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        Generate marketing content from verification results.

        Args:
            payload: Contains pipeline_id, results, content_type, audience

        Returns:
            Generated marketing content
        """
        content_type = payload.get("content_type", "blog")
        pipeline_id = payload.get("pipeline_id")
        results = payload.get("results", {})
        audience = payload.get("target_audience", "general")

        if content_type == "verification_announcement":
            content = await self._create_verification_announcement(pipeline_id, results, audience)
        elif content_type == "social_post":
            content = await self._create_social_post(pipeline_id, results, audience)
        elif content_type == "case_study":
            content = await self._create_case_study(pipeline_id, results, audience)
        elif content_type == "campaign":
            return await self._create_campaign(payload)
        else:
            raise ValueError(f"Unknown content type: {content_type}")

        return {
            "content_id": content.content_id,
            "content_type": content.content_type,
            "title": content.title,
            "body": content.body,
            "target_audience": content.target_audience,
            "keywords": content.keywords,
        }

    async def _create_verification_announcement(
        self,
        pipeline_id: str,
        results: dict[str, Any],
        audience: str,
    ) -> MarketingContent:
        """Create verification announcement content."""
        content_id = f"CONTENT-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}"

        # Extract key information
        verdict = results.get("final_result", {}).get("stages", {}).get("attestation", {}).get("result", {}).get("verdict", {})
        label = verdict.get("label", "unknown")
        confidence = verdict.get("confidence", 0) * 100

        stage_results = results.get("final_result", {}).get("stages", {})
        c2pa_result = stage_results.get("c2pa_verification", {}).get("result", {})
        detection_result = stage_results.get("ensemble_detection", {}).get("result", {})

        template = self._content_templates["verification_announcement"]

        body = template.format(
            title=f"Media Verification Complete: {label.title()}",
            introduction=f"Our verification pipeline has completed analysis of media item (Pipeline: {pipeline_id}).",
            media_description="User-submitted media for verification",
            verdict=label.title(),
            confidence=f"{confidence:.1f}",
            findings=self._format_findings(c2pa_result, detection_result),
            technical_details=self._format_technical_details(stage_results),
            boilerplate="TrustGuard AI provides automated media verification using C2PA provenance checking and ensemble deepfake detection.",
        )

        return MarketingContent(
            content_id=content_id,
            content_type="blog",
            title=f"Verification Result: {label.title()}",
            body=body,
            target_audience=audience,
            keywords=["verification", "deepfake", "C2PA", "media authenticity"],
        )

    async def _create_social_post(
        self,
        pipeline_id: str,
        results: dict[str, Any],
        audience: str,
    ) -> MarketingContent:
        """Create social media post."""
        content_id = f"CONTENT-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}"

        verdict = results.get("final_result", {}).get("stages", {}).get("attestation", {}).get("result", {}).get("verdict", {})
        label = verdict.get("label", "unknown")
        confidence = verdict.get("confidence", 0) * 100

        template = self._content_templates["social_post"]

        body = template.format(
            headline=f"🔍 Verification Complete: Media is {label.upper()}",
            key_statistic=f"Confidence: {confidence:.1f}% | Pipeline: {pipeline_id[:8]}",
            call_to_action="Verify your media at trustguard.ai",
            hashtags="AI Security MediaLiteracy",
        )

        return MarketingContent(
            content_id=content_id,
            content_type="social",
            title=f"Social Post: {label.title()}",
            body=body,
            target_audience=audience,
            keywords=["verification", "social", "deepfake"],
        )

    async def _create_case_study(
        self,
        pipeline_id: str,
        results: dict[str, Any],
        audience: str,
    ) -> MarketingContent:
        """Create case study content."""
        content_id = f"CONTENT-{pipeline_id[:8]}-{uuid.uuid4().hex[:8]}"

        template = self._content_templates["case_study"]

        body = template.format(
            title=f"Media Verification Pipeline Analysis",
            challenge="Customer needed to verify authenticity of submitted media",
            solution="TrustGuard AI 4-stage verification pipeline (C2PA → Ensemble → Evidence → Attestation)",
            results=f"Completed in {results.get('duration_ms', 0):.0f}ms with {results.get('stage_results', {}).get('attestation', {}).get('result', {}).get('verdict', {}).get('label', 'unknown')} verdict",
            verification_process="Automated provenance checking, multi-model detection, cryptographic evidence chain, signed attestation",
            conclusion="TrustGuard AI provides comprehensive, auditable media verification",
        )

        return MarketingContent(
            content_id=content_id,
            content_type="case_study",
            title="Case Study: Automated Media Verification",
            body=body,
            target_audience=audience,
            keywords=["case study", "verification", "pipeline", "enterprise"],
        )

    async def _create_campaign(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Create marketing campaign."""
        campaign_id = f"CAMP-{uuid.uuid4().hex[:8]}"

        campaign = Campaign(
            campaign_id=campaign_id,
            name=payload.get("name", "Verification Awareness Campaign"),
            objective=payload.get("objective", "Increase platform adoption"),
            target_audience=payload.get("target_audience", "enterprise"),
            channels=payload.get("channels", ["blog", "social", "email"]),
            content_plan=[],
            status="planned",
            created_at=datetime.utcnow(),
        )

        self._campaigns[campaign_id] = campaign

        return {
            "campaign_id": campaign_id,
            "name": campaign.name,
            "status": campaign.status,
        }

    def _format_findings(self, c2pa_result: dict, detection_result: dict) -> str:
        """Format findings for content."""
        findings = []

        if c2pa_result.get("verified"):
            findings.append("✅ C2PA provenance verified - valid manifest and signature")
        else:
            findings.append("❌ C2PA provenance verification failed")

        label = detection_result.get("label", "unknown")
        score = detection_result.get("ensemble_score", 0)
        findings.append(f"🔍 Ensemble detection: {label.title()} (score: {score:.2f})")

        if not detection_result.get("consensus", True):
            findings.append("⚠️ Models showed disagreement - result uncertain")

        return "\n".join(findings)

    def _format_technical_details(self, stage_results: dict) -> str:
        """Format technical details."""
        details = []

        for stage_name, stage_data in stage_results.items():
            result = stage_data.get("result", {})
            duration = stage_data.get("duration_ms", 0)
            details.append(f"**{stage_name.replace('_', ' ').title()}:** {duration:.0f}ms")

            if "model_results" in result:
                for mr in result["model_results"]:
                    details.append(f"  - {mr.get('model_name', 'Unknown')}: {mr.get('score', 0):.2f}")

        return "\n".join(details)

    async def handle_task(self, task: Task) -> dict[str, Any]:
        """Handle marketing task."""
        if task.type == "stage:marketing":
            return await self.analyze(task.payload)
        elif task.type == "create_content":
            return await self.analyze(task.payload)
        elif task.type == "create_campaign":
            return await self._create_campaign(task.payload)
        else:
            raise ValueError(f"Unknown task type: {task.type}")

    async def on_health_check(self) -> dict[str, Any]:
        """Health check for marketing agent."""
        return {
            "status": "healthy",
            "campaigns": len(self._campaigns),
            "templates_loaded": len(self._content_templates),
        }