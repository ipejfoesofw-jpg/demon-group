"""TrustGuard AI - Main FastAPI application."""
from contextlib import asynccontextmanager
import redis.asyncio as redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.openapi.utils import get_openapi
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

from app.core.config import settings
from app.core.database import init_db, close_db
from app.core.logging import setup_logging
from app.core.message_bus import get_message_bus, MessageBus
import app.core.message_bus as message_bus_module
from app.agents.base import AgentRegistry, get_agent_registry
from app.agents.chief import ChiefAgent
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
from app.api.v1.router import api_router
from app.websocket.handlers import websocket_endpoint
from app.core.middleware import (
    CorrelationIdMiddleware,
    AuditMiddleware,
)


# =============================================================================
# OpenAPI Security Schemes
# =============================================================================

# Bearer JWT Authentication
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    description="JWT Bearer token authentication. Obtain token via `/api/v1/auth/login` or `/api/v1/auth/register`.",
)

# API Key Authentication (for service-to-service)
api_key_header = APIKeyHeader(
    name="X-API-Key",
    description="API Key for service-to-service authentication. Generate keys in organization settings.",
)


# =============================================================================
# OpenAPI Response Models & Examples
# =============================================================================

class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., example="healthy", description="Service health status")
    version: str = Field(..., example="1.0.0", description="API version")
    service: str = Field(..., example="trustguard-ai", description="Service name")


class RootResponse(BaseModel):
    """Root endpoint response."""
    name: str = Field(..., example="TrustGuard AI")
    version: str = Field(..., example="1.0.0")
    description: str = Field(..., example="AI-powered synthetic media detection platform")
    docs: str = Field(..., example="/docs")


class ErrorResponse(BaseModel):
    """Standard error response."""
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")
    request_id: Optional[str] = Field(None, description="Request ID for debugging")


class ValidationErrorResponse(BaseModel):
    """Validation error response (422)."""
    detail: List[Dict[str, Any]] = Field(
        ...,
        example=[{
            "loc": ["body", "email"],
            "msg": "value is not a valid email address",
            "type": "value_error.email"
        }]
    )


# Common error examples
COMMON_ERROR_EXAMPLES = {
    400: {
        "description": "Bad Request",
        "content": {
            "application/json": {
                "example": {"detail": "Invalid request parameters", "error_code": "INVALID_REQUEST"}
            }
        }
    },
    401: {
        "description": "Unauthorized",
        "content": {
            "application/json": {
                "example": {"detail": "Not authenticated", "error_code": "UNAUTHORIZED"}
            }
        }
    },
    403: {
        "description": "Forbidden",
        "content": {
            "application/json": {
                "example": {"detail": "Insufficient permissions", "error_code": "FORBIDDEN"}
            }
        }
    },
    404: {
        "description": "Not Found",
        "content": {
            "application/json": {
                "example": {"detail": "Resource not found", "error_code": "NOT_FOUND"}
            }
        }
    },
    409: {
        "description": "Conflict",
        "content": {
            "application/json": {
                "example": {"detail": "Resource already exists", "error_code": "CONFLICT"}
            }
        }
    },
    422: {
        "description": "Validation Error",
        "content": {
            "application/json": {
                "example": {
                    "detail": [{
                        "loc": ["body", "email"],
                        "msg": "value is not a valid email address",
                        "type": "value_error.email"
                    }]
                }
            }
        }
    },
    429: {
        "description": "Rate Limited",
        "content": {
            "application/json": {
                "example": {"detail": "Rate limit exceeded", "error_code": "RATE_LIMITED"}
            }
        }
    },
    500: {
        "description": "Internal Server Error",
        "content": {
            "application/json": {
                "example": {"detail": "Internal server error", "error_code": "INTERNAL_ERROR"}
            }
        }
    },
    503: {
        "description": "Service Unavailable",
        "content": {
            "application/json": {
                "example": {"detail": "Service temporarily unavailable", "error_code": "SERVICE_UNAVAILABLE"}
            }
        }
    },
}


# =============================================================================
# OpenAPI Tags Metadata
# =============================================================================

OPENAPI_TAGS = [
    {
        "name": "auth",
        "description": "Authentication and authorization endpoints. Includes user registration, login, logout, token refresh, and CSRF protection.",
        "externalDocs": {
            "description": "Authentication Guide",
            "url": "https://docs.trustguard.ai/auth"
        }
    },
    {
        "name": "users",
        "description": "User profile and organization membership management. Get current user profile, update settings, change password, and manage organization members.",
    },
    {
        "name": "organizations",
        "description": "Organization management. Create, update, and manage organizations and their settings.",
    },
    {
        "name": "agents",
        "description": "AI Agent management. Create, list, update, and delete agents. Manage agent departments, skills, and capabilities. Agents are autonomous AI workers that can be assigned tasks.",
    },
    {
        "name": "skills",
        "description": "Skill management for agents. Skills extend agent capabilities with specialized functions.",
    },
    {
        "name": "runtime-agents",
        "description": "Live runtime agent monitoring. Real-time agent status, metrics, and WebSocket streaming for dashboard visualization. These are the live agents running on the message bus.",
    },
    {
        "name": "tasks",
        "description": "Task management system. Create, assign, and track tasks with dependencies, priorities, and event history. Tasks can be assigned to agents or users.",
    },
    {
        "name": "investigations",
        "description": "Synthetic media investigations. Full investigation lifecycle: create investigations, upload evidence (images, videos, audio, documents), run multi-provider analysis, and generate reports.",
    },
    {
        "name": "boardroom",
        "description": "Executive boardroom simulation. Multi-advisor decision sessions with cross-examination, voting, and consensus building. Create sessions, manage advisors, cast votes, and use templates.",
    },
    {
        "name": "marketing",
        "description": "Marketing agent operations. Campaign generation, content creation, and marketing analytics.",
    },
    {
        "name": "approvals",
        "description": "Approval workflow system. Request, review, and track approvals for sensitive operations.",
    },
    {
        "name": "audit",
        "description": "Audit logging and compliance. Track all system activities for security and compliance.",
    },
    {
        "name": "finance",
        "description": "Financial operations. Billing, usage tracking, and cost management.",
    },
]


# =============================================================================
# Webhook Callback Models (for async operations)
# =============================================================================

class WebhookPayload(BaseModel):
    """Base webhook payload for async callbacks."""
    event: str = Field(..., description="Event type identifier")
    timestamp: str = Field(..., description="ISO 8601 timestamp")
    payload: Dict[str, Any] = Field(..., description="Event-specific payload")
    signature: Optional[str] = Field(None, description="HMAC signature for verification")


class InvestigationCompleteWebhook(WebhookPayload):
    """Webhook fired when investigation completes."""
    event: str = Field(default="investigation.completed")
    payload: Dict[str, Any] = Field(
        ...,
        example={
            "investigation_id": "550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "consensus_label": "SYNTHETIC",
            "confidence": 0.94,
            "risk_score": 0.87,
            "report_url": "/api/v1/investigations/550e8400-e29b-41d4-a716-446655440000/report"
        }
    )


class JobCompleteWebhook(WebhookPayload):
    """Webhook fired when pipeline job completes."""
    event: str = Field(default="job.completed")
    payload: Dict[str, Any] = Field(
        ...,
        example={
            "job_id": "job_550e8400-e29b-41d4-a716-446655440000",
            "status": "completed",
            "result": {"detection": "AUTHENTIC", "confidence": 0.98},
            "duration_ms": 12500
        }
    )


class BoardroomDecisionWebhook(WebhookPayload):
    """Webhook fired when boardroom session reaches decision."""
    event: str = Field(default="boardroom.decision")
    payload: Dict[str, Any] = Field(
        ...,
        example={
            "session_id": "550e8400-e29b-41d4-a716-446655440000",
            "decision": "APPROVE",
            "rationale": "Consensus reached with 4/5 votes",
            "vote_breakdown": {"APPROVE": 4, "REJECT": 1, "ABSTAIN": 0}
        }
    )


# =============================================================================
# Lifespan Handler
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    await init_db()

    # Initialize Redis connection
    redis_client = redis.from_url(
        settings.REDIS_URL,
        max_connections=settings.REDIS_MAX_CONNECTIONS,
        decode_responses=True,
    )

    # Initialize message bus
    message_bus = MessageBus(
        redis_client=redis_client,
        stream_key="trustguard:messages",
        max_history=1000,
        stream_max_len=10000,
    )
    await message_bus.start()
    # Set global message bus in the module
    message_bus_module.message_bus = message_bus

    # Initialize agent registry and register agents
    registry = AgentRegistry(message_bus)

    # Register chief agent
    chief = ChiefAgent(message_bus)
    registry.register(chief)

    # Register specialist agents
    specialists = [
        C2PAVerifierAgent(message_bus),
        EnsembleDetectorAgent(message_bus),
        EvidenceChainAgent(message_bus),
        AttestorAgent(message_bus),
        RedTeamAgent(message_bus),
        InvestigationAgent(message_bus),
        MarketingAgent(message_bus),
        BoardroomAgent(message_bus),
    ]
    for agent in specialists:
        registry.register(agent)

    # Set global registry
    import app.agents.base as agents_base
    agents_base.agent_registry = registry

    # Start all agents
    await registry.start_all()

    print("🎭 TrustGuard AI Company started with agent workforce")

    yield

    # Shutdown
    await registry.stop_all()
    await message_bus_module.message_bus.stop()
    await redis_client.aclose()
    await close_db()


# =============================================================================
# Custom OpenAPI Schema Generation
# =============================================================================

def custom_openapi():
    """Generate custom OpenAPI schema with enhanced documentation."""
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title="TrustGuard AI API",
        version="1.0.0",
        description=(
            "## TrustGuard AI - Synthetic Media Detection Platform\n\n"
            "**AI-powered synthetic media detection and investigation platform.**\n\n"
            "TrustGuard AI provides a comprehensive suite of tools for detecting deepfakes, "
            "synthetic media, and AI-generated content across multiple modalities:\n\n"
            "### Core Capabilities\n"
            "- **Multi-modal Detection**: Images, video, audio, and document analysis\n"
            "- **Multi-provider Ensemble**: Aggregates results from multiple detection providers\n"
            "- **C2PA Verification**: Content provenance and authenticity verification\n"
            "- **Evidence Chain**: Immutable evidence tracking with Merkle proofs\n"
            "- **Executive Boardroom**: AI advisor simulation for decision support\n"
            "- **Red Team Testing**: Automated adversarial robustness evaluation\n\n"
            "### Authentication\n"
            "All endpoints (except `/health` and `/`) require authentication via:\n"
            "1. **JWT Bearer Token** - Obtain via `/api/v1/auth/login` or `/api/v1/auth/register`\n"
            "2. **API Key** - For service-to-service communication (header: `X-API-Key`)\n\n"
            "### Rate Limits\n"
            "- Authenticated requests: 1000 req/min\n"
            "- File uploads: 50 req/min\n"
            "- WebSocket connections: 10 per user\n\n"
            "### Webhooks\n"
            "Configure webhook URLs in organization settings to receive real-time events:\n"
            "- `investigation.completed` - Investigation analysis finished\n"
            "- `job.completed` - Pipeline job finished\n"
            "- `boardroom.decision` - Boardroom session reached decision\n\n"
            "### SDKs & Client Libraries\n"
            "- **Python**: `pip install trustguard-ai`\n"
            "- **TypeScript**: `npm install @trustguard/ai`\n\n"
            "### Support\n"
            "- Documentation: https://docs.trustguard.ai\n"
            "- API Status: https://status.trustguard.ai\n"
            "- Support: support@trustguard.ai\n"
        ),
        routes=app.routes,
        tags=OPENAPI_TAGS,
        servers=[
            {"url": "https://api.trustguard.ai", "description": "Production server"},
            {"url": "https://staging-api.trustguard.ai", "description": "Staging server"},
            {"url": "http://localhost:8000", "description": "Local development server"},
        ],
        contact={
            "name": "TrustGuard AI Support",
            "url": "https://trustguard.ai/support",
            "email": "support@trustguard.ai",
        },
        license_info={
            "name": "Proprietary",
            "url": "https://trustguard.ai/license",
        },
        terms_of_service="https://trustguard.ai/terms",
    )

    # Add security schemes
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT Bearer token obtained from `/api/v1/auth/login` or `/api/v1/auth/register`. "
                           "Include in Authorization header: `Authorization: Bearer <token>`",
        },
        "APIKeyAuth": {
            "type": "apiKey",
            "in": "header",
            "name": "X-API-Key",
            "description": "API Key for service-to-service authentication. "
                           "Generate in organization settings. Include in header: `X-API-Key: <key>`",
        },
        "CookieAuth": {
            "type": "apiKey",
            "in": "cookie",
            "name": "access_token",
            "description": "Cookie-based authentication for browser clients. "
                           "Automatically set on login. Includes CSRF protection via `csrf_token` cookie.",
        },
    }

    # Apply global security requirement
    openapi_schema["security"] = [
        {"BearerAuth": []},
        {"APIKeyAuth": []},
        {"CookieAuth": []},
    ]

    # Add common error responses to all operations
    for path_data in openapi_schema["paths"].values():
        for method_data in path_data.values():
            if isinstance(method_data, dict) and "responses" in method_data:
                responses = method_data["responses"]
                # Add common errors if not already present
                for code, error_spec in COMMON_ERROR_EXAMPLES.items():
                    if code not in responses:
                        responses[code] = error_spec

    # Add webhook callbacks
    openapi_schema["components"]["callbacks"] = {
        "investigationComplete": {
            "{$request.body.webhook_url}": {
                "post": {
                    "summary": "Investigation Completed Webhook",
                    "description": "Called when an investigation completes analysis.",
                    "operationId": "investigationCompleteWebhook",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/InvestigationCompleteWebhook"}
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Webhook received successfully"},
                        "4xx": {"description": "Client error - webhook not processed"},
                        "5xx": {"description": "Server error - will retry with exponential backoff"},
                    }
                }
            }
        },
        "jobComplete": {
            "{$request.body.webhook_url}": {
                "post": {
                    "summary": "Pipeline Job Completed Webhook",
                    "description": "Called when a pipeline job completes.",
                    "operationId": "jobCompleteWebhook",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/JobCompleteWebhook"}
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Webhook received successfully"},
                    }
                }
            }
        },
        "boardroomDecision": {
            "{$request.body.webhook_url}": {
                "post": {
                    "summary": "Boardroom Decision Webhook",
                    "description": "Called when a boardroom session reaches a decision.",
                    "operationId": "boardroomDecisionWebhook",
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/BoardroomDecisionWebhook"}
                            }
                        }
                    },
                    "responses": {
                        "200": {"description": "Webhook received successfully"},
                    }
                }
            }
        },
    }

    # Add webhook schemas to components
    openapi_schema["components"]["schemas"]["InvestigationCompleteWebhook"] = InvestigationCompleteWebhook.model_json_schema()
    openapi_schema["components"]["schemas"]["JobCompleteWebhook"] = JobCompleteWebhook.model_json_schema()
    openapi_schema["components"]["schemas"]["BoardroomDecisionWebhook"] = BoardroomDecisionWebhook.model_json_schema()

    # Add example responses to key endpoints
    _enhance_endpoint_examples(openapi_schema)

    app.openapi_schema = openapi_schema
    return app.openapi_schema


def _enhance_endpoint_examples(openapi_schema: Dict[str, Any]) -> None:
    """Add detailed examples to key endpoints."""
    paths = openapi_schema["paths"]

    # Auth endpoints examples
    if "/api/v1/auth/login" in paths:
        paths["/api/v1/auth/login"]["post"]["summary"] = "User Login"
        paths["/api/v1/auth/login"]["post"]["description"] = (
            "Authenticate with email and password. Returns access and refresh tokens "
            "via HTTP-only cookies. Also returns tokens in response body for API clients."
        )
        paths["/api/v1/auth/login"]["post"]["operationId"] = "authLogin"
        paths["/api/v1/auth/login"]["post"]["responses"]["200"]["content"]["application/json"]["examples"] = {
            "success": {
                "summary": "Successful login",
                "value": {
                    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                    "token_type": "bearer",
                    "expires_in": 1800
                }
            }
        }

    if "/api/v1/auth/register" in paths:
        paths["/api/v1/auth/register"]["post"]["summary"] = "User Registration"
        paths["/api/v1/auth/register"]["post"]["description"] = (
            "Register a new user account. Optionally create an organization during registration. "
            "Returns tokens via cookies and response body."
        )
        paths["/api/v1/auth/register"]["post"]["operationId"] = "authRegister"

    if "/api/v1/auth/refresh" in paths:
        paths["/api/v1/auth/refresh"]["post"]["summary"] = "Refresh Access Token"
        paths["/api/v1/auth/refresh"]["post"]["description"] = (
            "Rotate refresh token and obtain new access token. "
            "Uses refresh token from HTTP-only cookie."
        )
        paths["/api/v1/auth/refresh"]["post"]["operationId"] = "authRefreshToken"

    if "/api/v1/auth/logout" in paths:
        paths["/api/v1/auth/logout"]["post"]["summary"] = "User Logout"
        paths["/api/v1/auth/logout"]["post"]["description"] = (
            "Revoke refresh token and clear authentication cookies."
        )
        paths["/api/v1/auth/logout"]["post"]["operationId"] = "authLogout"

    if "/api/v1/auth/me" in paths:
        paths["/api/v1/auth/me"]["get"]["summary"] = "Get Current User"
        paths["/api/v1/auth/me"]["get"]["description"] = (
            "Get current authenticated user's profile information."
        )
        paths["/api/v1/auth/me"]["get"]["operationId"] = "authGetCurrentUser"

    # Runtime agents examples
    if "/api/v1/runtime/agents" in paths:
        paths["/api/v1/runtime/agents"]["get"]["summary"] = "List Runtime Agents"
        paths["/api/v1/runtime/agents"]["get"]["description"] = (
            "Get live status of all runtime agents running on the message bus. "
            "Returns real-time metrics, current task, and position for dashboard visualization."
        )
        paths["/api/v1/runtime/agents"]["get"]["operationId"] = "runtimeListAgents"
        paths["/api/v1/runtime/agents"]["get"]["responses"]["200"]["content"]["application/json"]["examples"] = {
            "agents": {
                "summary": "Agent fleet status",
                "value": [
                    {
                        "id": "chief",
                        "name": "Chief Agent",
                        "role": "Orchestrator",
                        "emoji": "👑",
                        "color": "#FFD700",
                        "department": "Executive",
                        "x": 50,
                        "y": 10,
                        "status": "idle",
                        "metrics": {"tasks_completed": 142, "avg_latency_ms": 234},
                        "current_task": None,
                        "capabilities": ["orchestration", "delegation", "pipeline_management"]
                    },
                    {
                        "id": "c2pa_verifier",
                        "name": "C2PA Verifier",
                        "role": "Provenance Verification",
                        "emoji": "🔏",
                        "color": "#00FF7F",
                        "department": "Detection",
                        "x": 20,
                        "y": 40,
                        "status": "active",
                        "metrics": {"tasks_completed": 89, "avg_latency_ms": 1200},
                        "current_task": "job_550e8400-e29b-41d4-a716-446655440000",
                        "capabilities": ["c2pa_verification", "manifest_validation", "provenance_tracking"]
                    }
                ]
            }
        }

    if "/api/v1/runtime/pipeline/stats" in paths:
        paths["/api/v1/runtime/pipeline/stats"]["get"]["summary"] = "Get Pipeline Statistics"
        paths["/api/v1/runtime/pipeline/stats"]["get"]["description"] = (
            "Get real-time pipeline statistics from the chief agent. "
            "Includes job counts by status and average processing duration."
        )
        paths["/api/v1/runtime/pipeline/stats"]["get"]["operationId"] = "runtimeGetPipelineStats"
        paths["/api/v1/runtime/pipeline/stats"]["get"]["responses"]["200"]["content"]["application/json"]["examples"] = {
            "stats": {
                "summary": "Pipeline statistics",
                "value": {
                    "total_jobs": 1523,
                    "queued": 12,
                    "active": 5,
                    "completed": 1480,
                    "failed": 26,
                    "avg_duration": 12.4
                }
            }
        }

    if "/api/v1/runtime/pipeline/jobs" in paths:
        paths["/api/v1/runtime/pipeline/jobs"]["post"]["summary"] = "Submit Detection Job"
        paths["/api/v1/runtime/pipeline/jobs"]["post"]["description"] = (
            "Submit a new synthetic media detection job to the pipeline. "
            "The chief agent will orchestrate the multi-agent analysis workflow."
        )
        paths["/api/v1/runtime/pipeline/jobs"]["post"]["operationId"] = "runtimeSubmitJob"
        paths["/api/v1/runtime/pipeline/jobs"]["post"]["requestBody"]["content"]["application/json"]["examples"] = {
            "image_job": {
                "summary": "Image detection job",
                "value": {
                    "media_id": "img_550e8400-e29b-41d4-a716-446655440000",
                    "media_type": "image",
                    "priority": 5
                }
            },
            "video_job": {
                "summary": "Video detection job",
                "value": {
                    "media_id": "vid_550e8400-e29b-41d4-a716-446655440000",
                    "media_type": "video",
                    "priority": 10
                }
            }
        }

    # Investigations examples
    if "/api/v1/investigations" in paths:
        paths["/api/v1/investigations"]["post"]["summary"] = "Create Investigation"
        paths["/api/v1/investigations"]["post"]["description"] = (
            "Create a new synthetic media investigation. "
            "Specify priority, modalities to analyze, and preferred providers. "
            "Then upload evidence and start analysis."
        )
        paths["/api/v1/investigations"]["post"]["operationId"] = "investigationsCreate"
        paths["/api/v1/investigations"]["post"]["requestBody"]["content"]["application/json"]["examples"] = {
            "deepfake_investigation": {
                "summary": "Deepfake investigation",
                "value": {
                    "title": "CEO Deepfake Video Analysis",
                    "description": "Suspected deepfake video of CEO announcing fake acquisition",
                    "priority": "HIGH",
                    "modalities": ["video", "audio"],
                    "providers": ["sensity", "reality_defender", "duckduckgo"]
                }
            },
            "document_forgery": {
                "summary": "Document forgery investigation",
                "value": {
                    "title": "Contract Forgery Detection",
                    "description": "Verify authenticity of signed contract PDF",
                    "priority": "NORMAL",
                    "modalities": ["document"],
                    "providers": ["c2pa", "adobe"]
                }
            }
        }

    if "/api/v1/investigations/{investigation_id}/evidence" in paths:
        paths["/api/v1/investigations/{investigation_id}/evidence"]["post"]["summary"] = "Upload Evidence"
        paths["/api/v1/investigations/{investigation_id}/evidence"]["post"]["description"] = (
            "Upload evidence file (image, video, audio, or document) for analysis. "
            "File is hashed (SHA256) and stored in object storage. "
            "Supports files up to 500MB."
        )
        paths["/api/v1/investigations/{investigation_id}/evidence"]["post"]["operationId"] = "investigationsUploadEvidence"

    # Boardroom examples
    if "/api/v1/boardroom/sessions" in paths:
        paths["/api/v1/boardroom/sessions"]["post"]["summary"] = "Create Boardroom Session"
        paths["/api/v1/boardroom/sessions"]["post"]["description"] = (
            "Create a new executive boardroom session with AI advisors. "
            "Configure advisors, voting rules, and cross-examination rounds. "
            "Advisors debate the topic and vote to reach consensus."
        )
        paths["/api/v1/boardroom/sessions"]["post"]["operationId"] = "boardroomCreateSession"
        paths["/api/v1/boardroom/sessions"]["post"]["requestBody"]["content"]["application/json"]["examples"] = {
            "strategic_decision": {
                "summary": "Strategic decision session",
                "value": {
                    "title": "Q3 Product Strategy",
                    "description": "Decide on voice detection vs document detection priority",
                    "topic": "Should we prioritize voice deepfake detection or document forgery detection for Q3?",
                    "advisors": [
                        {"advisor_id": "cpo", "role": "CPO"},
                        {"advisor_id": "cto", "role": "CTO"},
                        {"advisor_id": "cmo", "role": "CMO"},
                        {"advisor_id": "cfo", "role": "CFO"}
                    ],
                    "require_unanimous": False,
                    "quorum": 3,
                    "cross_examination_enabled": True,
                    "cross_examination_rounds": 2
                }
            }
        }

    if "/api/v1/boardroom/sessions/{session_id}/vote" in paths:
        paths["/api/v1/boardroom/sessions/{session_id}/vote"]["post"]["summary"] = "Cast Vote"
        paths["/api/v1/boardroom/sessions/{session_id}/vote"]["post"]["description"] = (
            "Cast a vote in an active boardroom session. "
            "Advisors can vote APPROVE, REJECT, or ABSTAIN with rationale. "
            "Votes are weighted by advisor's vote_weight."
        )
        paths["/api/v1/boardroom/sessions/{session_id}/vote"]["post"]["operationId"] = "boardroomCastVote"

    # WebSocket endpoint documentation
    if "/ws" in paths:
        paths["/ws"]["get"]["summary"] = "WebSocket Connection"
        paths["/ws"]["get"]["description"] = (
            "Establish WebSocket connection for real-time updates. "
            "Supports subscriptions to: agent status, pipeline jobs, investigations, "
            "boardroom sessions, and message bus events.\n\n"
            "**Message Format:**\n"
            "```json\n"
            "{\n"
            '  "type": "subscribe",\n'
            '  "channels": ["agents", "pipeline", "investigations"]\n'
            "}\n"
            "```\n\n"
            "**Event Types:**\n"
            "- `agent.status` - Agent status changed\n"
            "- `job.progress` - Pipeline job progress update\n"
            "- `investigation.update` - Investigation status changed\n"
            "- `boardroom.turn` - New advisor turn in session\n"
            "- `message.bus` - Raw message bus event"
        )
        paths["/ws"]["get"]["operationId"] = "websocketConnect"

    # Health check
    if "/health" in paths:
        paths["/health"]["get"]["summary"] = "Health Check"
        paths["/health"]["get"]["description"] = "Simple health check endpoint for load balancers and monitoring."
        paths["/health"]["get"]["operationId"] = "healthCheck"
        paths["/health"]["get"]["responses"]["200"]["content"]["application/json"]["examples"] = {
            "healthy": {
                "summary": "Service healthy",
                "value": {"status": "healthy", "version": "1.0.0", "service": "trustguard-ai"}
            }
        }

    if "/" in paths:
        paths["/"]["get"]["summary"] = "Root Endpoint"
        paths["/"]["get"]["description"] = "Basic API information and documentation links."
        paths["/"]["get"]["operationId"] = "root"


# =============================================================================
# FastAPI Application
# =============================================================================

app = FastAPI(
    title="TrustGuard AI",
    version="1.0.0",
    description=(
        "## TrustGuard AI - Synthetic Media Detection Platform\n\n"
        "**AI-powered synthetic media detection and investigation platform.**\n\n"
        "TrustGuard AI provides a comprehensive suite of tools for detecting deepfakes, "
        "synthetic media, and AI-generated content across multiple modalities:\n\n"
        "### Core Capabilities\n"
        "- **Multi-modal Detection**: Images, video, audio, and document analysis\n"
        "- **Multi-provider Ensemble**: Aggregates results from multiple detection providers\n"
        "- **C2PA Verification**: Content provenance and authenticity verification\n"
        "- **Evidence Chain**: Immutable evidence tracking with Merkle proofs\n"
        "- **Executive Boardroom**: AI advisor simulation for decision support\n"
        "- **Red Team Testing**: Automated adversarial robustness evaluation\n\n"
        "### Authentication\n"
        "All endpoints (except `/health` and `/`) require authentication via:\n"
        "1. **JWT Bearer Token** - Obtain via `/api/v1/auth/login` or `/api/v1/auth/register`\n"
        "2. **API Key** - For service-to-service communication (header: `X-API-Key`)\n\n"
        "### Rate Limits\n"
        "- Authenticated requests: 1000 req/min\n"
        "- File uploads: 50 req/min\n"
        "- WebSocket connections: 10 per user\n\n"
        "### Webhooks\n"
        "Configure webhook URLs in organization settings to receive real-time events:\n"
        "- `investigation.completed` - Investigation analysis finished\n"
        "- `job.completed` - Pipeline job finished\n"
        "- `boardroom.decision` - Boardroom session reached decision\n\n"
        "### SDKs & Client Libraries\n"
        "- **Python**: `pip install trustguard-ai`\n"
        "- **TypeScript**: `npm install @trustguard/ai`\n\n"
        "### Support\n"
        "- Documentation: https://docs.trustguard.ai\n"
        "- API Status: https://status.trustguard.ai\n"
        "- Support: support@trustguard.ai\n"
    ),
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
    lifespan=lifespan,
    contact={
        "name": "TrustGuard AI Support",
        "url": "https://trustguard.ai/support",
        "email": "support@trustguard.ai",
    },
    license_info={
        "name": "Proprietary",
        "url": "https://trustguard.ai/license",
    },
    terms_of_service="https://trustguard.ai/terms",
    openapi_tags=OPENAPI_TAGS,
    servers=[
        {"url": "https://api.trustguard.ai", "description": "Production server"},
        {"url": "https://staging-api.trustguard.ai", "description": "Staging server"},
        {"url": "http://localhost:8000", "description": "Local development server"},
    ],
)

# Setup structured logging
setup_logging(
    level=settings.LOG_LEVEL,
    format_type=settings.LOG_FORMAT,
    log_file=settings.LOG_FILE,
    log_rotation=settings.LOG_ROTATION,
    log_retention_days=settings.LOG_RETENTION_DAYS,
    max_file_size_mb=settings.LOG_MAX_FILE_SIZE_MB,
    enable_aggregator=True,
)

# Override default OpenAPI generation
app.openapi = custom_openapi

# Correlation ID Middleware (must be first to wrap all other middleware)
app.add_middleware(CorrelationIdMiddleware)

# Audit Middleware
app.add_middleware(AuditMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host
if not settings.DEBUG:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS,
    )

# Include API router
app.include_router(api_router, prefix="/api/v1")

# WebSocket endpoint
app.add_websocket_route("/ws", websocket_endpoint)


# =============================================================================
# Core Endpoints
# =============================================================================

@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Health Check",
    description="Simple health check endpoint for load balancers and monitoring.",
    operation_id="healthCheck",
    responses={
        200: {
            "description": "Service is healthy",
            "content": {
                "application/json": {
                    "example": {"status": "healthy", "version": "1.0.0", "service": "trustguard-ai"}
                }
            }
        },
        503: COMMON_ERROR_EXAMPLES[503],
    },
)
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "service": "trustguard-ai",
    }


@app.get(
    "/",
    response_model=RootResponse,
    tags=["root"],
    summary="Root Endpoint",
    description="Basic API information and documentation links.",
    operation_id="root",
    responses={
        200: {
            "description": "API information",
            "content": {
                "application/json": {
                    "example": {
                        "name": "TrustGuard AI",
                        "version": "1.0.0",
                        "description": "AI-powered synthetic media detection platform",
                        "docs": "/docs"
                    }
                }
            }
        }
    },
)
async def root():
    """Root endpoint."""
    return {
        "name": "TrustGuard AI",
        "version": "1.0.0",
        "description": "AI-powered synthetic media detection platform",
        "docs": "/docs",
    }


# =============================================================================
# OpenAPI Spec Export Endpoint (for external tools)
# =============================================================================

@app.get(
    "/openapi.yaml",
    tags=["meta"],
    summary="OpenAPI Specification (YAML)",
    description="Download the OpenAPI 3.1 specification in YAML format for external tooling.",
    operation_id="getOpenAPISpecYAML",
    include_in_schema=False,
)
async def get_openapi_yaml():
    """Get OpenAPI spec in YAML format."""
    from fastapi.responses import Response
    import yaml
    openapi_schema = app.openapi()
    yaml_content = yaml.dump(openapi_schema, sort_keys=False, allow_unicode=True)
    return Response(content=yaml_content, media_type="application/x-yaml")


@app.get(
    "/openapi.json",
    tags=["meta"],
    summary="OpenAPI Specification (JSON)",
    description="Download the OpenAPI 3.1 specification in JSON format for external tooling.",
    operation_id="getOpenAPISpecJSON",
    include_in_schema=False,
)
async def get_openapi_json():
    """Get OpenAPI spec in JSON format."""
    from fastapi.responses import JSONResponse
    openapi_schema = app.openapi()
    return JSONResponse(content=openapi_schema)