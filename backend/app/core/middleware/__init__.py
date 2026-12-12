"""
Middleware package for TrustGuard AI.
"""
from app.core.middleware.logging_middleware import (
    CorrelationIdMiddleware,
    create_correlation_middleware,
    get_correlation_id_from_request,
    get_request_id_from_request,
    get_trace_id_from_request,
    get_span_id_from_request,
)

from app.core.middleware.audit_middleware import (
    AuditMiddleware,
    create_audit_middleware,
)

__all__ = [
    "CorrelationIdMiddleware",
    "create_correlation_middleware",
    "get_correlation_id_from_request",
    "get_request_id_from_request",
    "get_trace_id_from_request",
    "get_span_id_from_request",
    "AuditMiddleware",
    "create_audit_middleware",
]