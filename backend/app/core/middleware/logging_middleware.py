"""
Correlation ID middleware for TrustGuard AI.

Extracts/generates X-Correlation-ID, X-Request-ID, and trace headers,
propagates them through context variables for structured logging.
"""
import uuid
import time
from typing import Callable, Optional
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from app.core.logging import (
    correlation_id_var,
    request_id_var,
    trace_id_var,
    span_id_var,
    user_id_var,
    org_id_var,
    generate_correlation_id,
    generate_request_id,
    generate_trace_id,
    generate_span_id,
    get_correlation_id,
    get_request_id,
    get_trace_id,
    get_span_id,
    performance_logger,
)


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """
    Middleware to extract/generate correlation IDs and trace context.

    Headers handled:
    - X-Correlation-ID: Business correlation ID (generated if missing)
    - X-Request-ID: Request ID (generated if missing)
    - traceparent: W3C Trace Context (trace-id, parent-id)
    - tracestate: W3C Trace State

    All IDs are available via context variables for structured logging.
    """

    def __init__(
        self,
        app: ASGIApp,
        correlation_header: str = "X-Correlation-ID",
        request_header: str = "X-Request-ID",
        trace_header: str = "traceparent",
        generate_if_missing: bool = True,
        propagate_headers: bool = True,
    ):
        super().__init__(app)
        self.correlation_header = correlation_header
        self.request_header = request_header
        self.trace_header = trace_header
        self.generate_if_missing = generate_if_missing
        self.propagate_headers = propagate_headers

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.perf_counter()

        # Extract or generate correlation ID
        correlation_id = request.headers.get(self.correlation_header)
        if not correlation_id and self.generate_if_missing:
            correlation_id = generate_correlation_id()

        # Extract or generate request ID
        request_id = request.headers.get(self.request_header)
        if not request_id and self.generate_if_missing:
            request_id = generate_request_id()

        # Extract or generate trace context (W3C Trace Context)
        trace_parent = request.headers.get(self.trace_header)
        if trace_parent:
            # Parse traceparent: version-trace-id-parent-id-flags
            parts = trace_parent.split("-")
            if len(parts) >= 3:
                trace_id = parts[1]
                span_id = parts[2]
            else:
                trace_id = generate_trace_id()
                span_id = generate_span_id()
        else:
            trace_id = generate_trace_id()
            span_id = generate_span_id()

        # Extract user/org IDs from request state (set by auth middleware)
        user_id = getattr(request.state, "user_id", None)
        org_id = getattr(request.state, "organization_id", None)

        # Set context variables
        correlation_id_var.set(correlation_id)
        request_id_var.set(request_id)
        trace_id_var.set(trace_id)
        span_id_var.set(span_id)
        if user_id:
            user_id_var.set(user_id)
        if org_id:
            org_id_var.set(org_id)

        # Add request context to request state for downstream access
        request.state.correlation_id = correlation_id
        request.state.request_id = request_id
        request.state.trace_id = trace_id
        request.state.span_id = span_id

        # Process request
        try:
            response = await call_next(request)
        except Exception as e:
            # Log exception with full context
            duration_ms = (time.perf_counter() - start_time) * 1000
            performance_logger.request_duration(
                path=request.url.path,
                method=request.method,
                duration_ms=duration_ms,
                status_code=500,
                error=str(e),
            )
            raise

        # Calculate duration
        duration_ms = (time.perf_counter() - start_time) * 1000

        # Add correlation headers to response
        if self.propagate_headers:
            if correlation_id:
                response.headers[self.correlation_header] = correlation_id
            if request_id:
                response.headers[self.request_header] = request_id
            # W3C Trace Context response header
            response.headers["traceparent"] = f"00-{trace_id}-{span_id}-01"

        # Log request completion
        performance_logger.request_duration(
            path=request.url.path,
            method=request.method,
            duration_ms=duration_ms,
            status_code=response.status_code,
        )

        return response


def get_correlation_id_from_request(request: Request) -> Optional[str]:
    """Get correlation ID from request state."""
    return getattr(request.state, "correlation_id", None)


def get_request_id_from_request(request: Request) -> Optional[str]:
    """Get request ID from request state."""
    return getattr(request.state, "request_id", None)


def get_trace_id_from_request(request: Request) -> Optional[str]:
    """Get trace ID from request state."""
    return getattr(request.state, "trace_id", None)


def get_span_id_from_request(request: Request) -> Optional[str]:
    """Get span ID from request state."""
    return getattr(request.state, "span_id", None)


class WebSocketCorrelationMiddleware:
    """
    WebSocket middleware for correlation ID propagation.

    Extracts correlation IDs from WebSocket handshake headers
    and sets them in context variables for the connection lifetime.
    """

    def __init__(
        self,
        correlation_header: str = "X-Correlation-ID",
        request_header: str = "X-Request-ID",
    ):
        self.correlation_header = correlation_header
        self.request_header = request_header

    async def __call__(self, scope, receive, send):
        if scope["type"] != "websocket":
            return await self.app(scope, receive, send)

        # Extract headers from scope
        headers = dict(scope.get("headers", []))
        correlation_id = headers.get(self.correlation_header.lower().encode(), b"").decode()
        request_id = headers.get(self.request_header.lower().encode(), b"").decode()

        if not correlation_id:
            correlation_id = generate_correlation_id()
        if not request_id:
            request_id = generate_request_id()

        trace_id = generate_trace_id()
        span_id = generate_span_id()

        # Set context variables for this connection
        correlation_id_var.set(correlation_id)
        request_id_var.set(request_id)
        trace_id_var.set(trace_id)
        span_id_var.set(span_id)

        # Create a wrapper to maintain context
        async def wrapped_receive():
            return await receive()

        async def wrapped_send(message):
            # Add correlation headers to WebSocket messages if needed
            if message.get("type") == "websocket.accept":
                # Can't easily add headers after accept, but we have them in context
                pass
            await send(message)

        # Store in scope for access in handlers
        scope["correlation_id"] = correlation_id
        scope["request_id"] = request_id
        scope["trace_id"] = trace_id
        scope["span_id"] = span_id

        # Call the next middleware/app
        from app.websocket.handlers import websocket_endpoint
        await websocket_endpoint(scope, wrapped_receive, wrapped_send)


def create_correlation_middleware(
    correlation_header: str = "X-Correlation-ID",
    request_header: str = "X-Request-ID",
    trace_header: str = "traceparent",
) -> Callable[[ASGIApp], CorrelationIdMiddleware]:
    """Factory function to create correlation ID middleware with custom headers."""
    def middleware(app: ASGIApp) -> CorrelationIdMiddleware:
        return CorrelationIdMiddleware(
            app=app,
            correlation_header=correlation_header,
            request_header=request_header,
            trace_header=trace_header,
        )
    return middleware