"""
Audit logging middleware for TrustGuard AI.

Automatically logs security-relevant events:
- Authentication events (login, logout, token refresh)
- Data access (read/write/delete/export)
- Admin actions
- Security events (unauthorized, forbidden, rate limited)
- Configuration changes
"""
import time
import json
from typing import Callable, Optional, Set
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

from app.core.logging import (
    audit_logger,
    security_logger,
    get_correlation_id,
    get_request_id,
    get_trace_id,
    get_span_id,
    get_user_id,
    get_org_id,
    user_id_var,
    org_id_var,
)


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware for automatic audit logging.

    Logs:
    - All authenticated requests (data access)
    - Authentication endpoints (login, logout, register)
    - Admin endpoints
    - Security events (401, 403, 429)
    """

    def __init__(
        self,
        app: ASGIApp,
        # Paths to audit (exact match or prefix)
        audit_paths: Optional[Set[str]] = None,
        # Paths to exclude from audit logging
        excluded_paths: Optional[Set[str]] = None,
        # Whether to log request/response bodies (for sensitive endpoints)
        log_bodies: bool = False,
        # Max body length to log
        max_body_length: int = 1000,
    ):
        super().__init__(app)

        # Default paths that should always be audited
        self.audit_paths = audit_paths or {
            "/api/v1/auth/",
            "/api/v1/admin/",
            "/api/v1/organizations/",
            "/api/v1/users/",
            "/api/v1/audit/",
        }

        # Paths to exclude from audit logging
        self.excluded_paths = excluded_paths or {
            "/health",
            "/",
            "/openapi.json",
            "/openapi.yaml",
            "/docs",
            "/redoc",
            "/favicon.ico",
        }

        self.log_bodies = log_bodies
        self.max_body_length = max_body_length

    def _should_audit(self, path: str) -> bool:
        """Check if path should be audited."""
        # Check exclusions first
        for excluded in self.excluded_paths:
            if path == excluded or path.startswith(excluded.rstrip("*")):
                return False

        # Check audit paths
        for audit_path in self.audit_paths:
            if path.startswith(audit_path):
                return True

        return False

    def _is_auth_endpoint(self, path: str) -> bool:
        """Check if path is an authentication endpoint."""
        auth_paths = {
            "/api/v1/auth/login",
            "/api/v1/auth/register",
            "/api/v1/auth/logout",
            "/api/v1/auth/refresh",
            "/api/v1/auth/me",
            "/api/v1/auth/forgot-password",
            "/api/v1/auth/reset-password",
            "/api/v1/auth/mfa/",
        }
        return any(path.startswith(p) for p in auth_paths)

    def _is_admin_endpoint(self, path: str) -> bool:
        """Check if path is an admin endpoint."""
        return path.startswith("/api/v1/admin/")

    def _get_action_from_method(self, method: str) -> str:
        """Map HTTP method to action."""
        mapping = {
            "GET": "read",
            "POST": "write",
            "PUT": "write",
            "PATCH": "write",
            "DELETE": "delete",
        }
        return mapping.get(method, "unknown")

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        path = request.url.path
        method = request.method

        # Skip if not auditable
        if not self._should_audit(path):
            return await call_next(request)

        start_time = time.perf_counter()

        # Get user/org from request state (set by auth middleware)
        user_id = getattr(request.state, "user_id", None)
        org_id = getattr(request.state, "organization_id", None)

        # Set context vars for logging
        if user_id:
            user_id_var.set(user_id)
        if org_id:
            org_id_var.set(org_id)

        # Extract request info
        ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")

        # Try to get resource info from path
        resource_type, resource_id = self._extract_resource_info(path)

        # Process request
        response = await call_next(request)

        duration_ms = (time.perf_counter() - start_time) * 1000

        # Determine what to log based on endpoint type and response
        if self._is_auth_endpoint(path):
            await self._log_auth_event(request, response, path, method, user_id, org_id, ip, user_agent, duration_ms)
        elif self._is_admin_endpoint(path):
            await self._log_admin_event(request, response, path, method, user_id, org_id, ip, user_agent, duration_ms)
        else:
            await self._log_data_access(request, response, path, method, user_id, org_id, resource_type, resource_id, ip, user_agent, duration_ms)

        # Log security events for error responses
        if response.status_code == 401:
            security_logger.unauthorized_access(
                ip=ip,
                path=path,
                method=method,
                user_id=user_id,
            )
        elif response.status_code == 403:
            security_logger.forbidden_access(
                user_id=user_id or "unknown",
                org_id=org_id or "unknown",
                path=path,
                required_permission="unknown",
            )
        elif response.status_code == 429:
            security_logger.rate_limit_exceeded(
                ip=ip,
                path=path,
                limit=0,  # Would need rate limiter to provide this
                window="unknown",
            )

        return response

    def _extract_resource_info(self, path: str) -> tuple:
        """Extract resource type and ID from path."""
        # Remove leading /api/v1/
        if path.startswith("/api/v1/"):
            path = path[8:]

        parts = path.strip("/").split("/")

        if not parts:
            return "unknown", "unknown"

        resource_type = parts[0].rstrip("s")  # organizations -> organization

        # Look for UUID in path parts
        resource_id = "unknown"
        for part in parts[1:]:
            if len(part) == 36 and part.count("-") == 4:  # UUID format
                resource_id = part
                break

        return resource_type, resource_id

    async def _log_auth_event(
        self,
        request: Request,
        response: Response,
        path: str,
        method: str,
        user_id: Optional[str],
        org_id: Optional[str],
        ip: str,
        user_agent: str,
        duration_ms: float,
    ) -> None:
        """Log authentication events."""
        success = response.status_code < 400

        if "/login" in path:
            audit_logger._logger.info(
                "User login attempt",
                extra={
                    "event_type": "login",
                    "user_id": user_id,
                    "organization_id": org_id,
                    "success": success,
                    "ip": ip,
                    "user_agent": user_agent,
                    "duration_ms": duration_ms,
                    "status_code": response.status_code,
                }
            )
        elif "/logout" in path:
            audit_logger._logger.info(
                "User logout",
                extra={
                    "event_type": "logout",
                    "user_id": user_id,
                    "organization_id": org_id,
                    "ip": ip,
                    "user_agent": user_agent,
                    "duration_ms": duration_ms,
                }
            )
        elif "/refresh" in path:
            audit_logger._logger.info(
                "Token refresh",
                extra={
                    "event_type": "token_refresh",
                    "user_id": user_id,
                    "organization_id": org_id,
                    "success": success,
                    "ip": ip,
                    "duration_ms": duration_ms,
                    "status_code": response.status_code,
                }
            )
        elif "/register" in path:
            audit_logger._logger.info(
                "User registration",
                extra={
                    "event_type": "register",
                    "user_id": user_id,
                    "organization_id": org_id,
                    "success": success,
                    "ip": ip,
                    "user_agent": user_agent,
                    "duration_ms": duration_ms,
                    "status_code": response.status_code,
                }
            )
        elif "/mfa" in path:
            # Determine MFA action from path
            if "/enable" in path:
                action = "enable"
            elif "/disable" in path:
                action = "disable"
            elif "/verify" in path:
                action = "verify"
            else:
                action = "unknown"

            audit_logger._logger.info(
                f"MFA {action}",
                extra={
                    "event_type": f"mfa_{action}",
                    "user_id": user_id,
                    "organization_id": org_id,
                    "success": success,
                    "ip": ip,
                    "duration_ms": duration_ms,
                    "status_code": response.status_code,
                }
            )

    async def _log_admin_event(
        self,
        request: Request,
        response: Response,
        path: str,
        method: str,
        user_id: Optional[str],
        org_id: Optional[str],
        ip: str,
        user_agent: str,
        duration_ms: float,
    ) -> None:
        """Log admin actions."""
        success = response.status_code < 400
        action = self._get_action_from_method(method)

        # Extract target info from path
        target_type, target_id = self._extract_resource_info(path)

        audit_logger.admin_action(
            user_id=user_id or "unknown",
            org_id=org_id or "unknown",
            action=action,
            target_type=target_type,
            target_id=target_id,
            details={
                "path": path,
                "method": method,
                "status_code": response.status_code,
                "ip": ip,
                "user_agent": user_agent,
                "duration_ms": duration_ms,
            }
        )

    async def _log_data_access(
        self,
        request: Request,
        response: Response,
        path: str,
        method: str,
        user_id: Optional[str],
        org_id: Optional[str],
        resource_type: str,
        resource_id: str,
        ip: str,
        user_agent: str,
        duration_ms: float,
    ) -> None:
        """Log data access events."""
        # Only log successful data access
        if response.status_code >= 400:
            return

        action = self._get_action_from_method(method)

        # Skip logging for list/read-only endpoints if desired
        # (can be configured based on sensitivity)

        audit_logger.data_access(
            user_id=user_id or "unknown",
            org_id=org_id or "unknown",
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            details={
                "path": path,
                "method": method,
                "status_code": response.status_code,
                "ip": ip,
                "user_agent": user_agent,
                "duration_ms": duration_ms,
            }
        )


class AuditLogMiddleware:
    """
    Alternative middleware implementation using a simpler approach.

    This version uses a functional style and can be added as a simple
    middleware function instead of a class.
    """

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        path = request.url.path
        method = request.method

        # Check if we should audit
        audit_paths = {
            "/api/v1/auth/",
            "/api/v1/admin/",
            "/api/v1/organizations/",
            "/api/v1/users/",
            "/api/v1/audit/",
        }
        excluded_paths = {
            "/health",
            "/",
            "/openapi.json",
            "/openapi.yaml",
            "/docs",
            "/redoc",
        }

        should_audit = False
        for excluded in excluded_paths:
            if path == excluded or path.startswith(excluded):
                should_audit = False
                break
        else:
            for audit_path in audit_paths:
                if path.startswith(audit_path):
                    should_audit = True
                    break

        if not should_audit:
            await self.app(scope, receive, send)
            return

        start_time = time.perf_counter()

        # Get user info from scope (set by auth middleware)
        user_id = scope.get("user_id")
        org_id = scope.get("organization_id")

        if user_id:
            user_id_var.set(user_id)
        if org_id:
            org_id_var.set(org_id)

        # Capture response
        response_status = None
        response_body = b""

        async def send_wrapper(message):
            nonlocal response_status, response_body
            if message["type"] == "http.response.start":
                response_status = message["status"]
            elif message["type"] == "http.response.body":
                response_body += message.get("body", b"")
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        except Exception as e:
            # Log exception
            duration_ms = (time.perf_counter() - start_time) * 1000
            audit_logger._logger.error(
                "Request failed with exception",
                extra={
                    "event_type": "request_exception",
                    "path": path,
                    "method": method,
                    "user_id": user_id,
                    "organization_id": org_id,
                    "error": str(e),
                    "duration_ms": duration_ms,
                },
                exc_info=True
            )
            raise

        duration_ms = (time.perf_counter() - start_time) * 1000

        # Log based on endpoint
        if path.startswith("/api/v1/auth/"):
            self._log_auth(path, method, user_id, org_id, response_status, duration_ms)
        elif path.startswith("/api/v1/admin/"):
            self._log_admin(path, method, user_id, org_id, response_status, duration_ms)
        else:
            self._log_access(path, method, user_id, org_id, response_status, duration_ms)

    def _log_auth(self, path: str, method: str, user_id: str, org_id: str, status: int, duration_ms: float):
        """Log auth event."""
        success = status < 400 if status else False
        event_type = "unknown"

        if "/login" in path:
            event_type = "login"
        elif "/logout" in path:
            event_type = "logout"
        elif "/refresh" in path:
            event_type = "token_refresh"
        elif "/register" in path:
            event_type = "register"
        elif "/mfa" in path:
            if "/enable" in path:
                event_type = "mfa_enable"
            elif "/disable" in path:
                event_type = "mfa_disable"
            elif "/verify" in path:
                event_type = "mfa_verify"

        audit_logger._logger.info(
            f"Auth event: {event_type}",
            extra={
                "event_type": event_type,
                "user_id": user_id,
                "organization_id": org_id,
                "success": success,
                "status_code": status,
                "duration_ms": duration_ms,
            }
        )

    def _log_admin(self, path: str, method: str, user_id: str, org_id: str, status: int, duration_ms: float):
        """Log admin event."""
        from app.core.logging import get_correlation_id, get_request_id
        audit_logger.admin_action(
            user_id=user_id or "unknown",
            org_id=org_id or "unknown",
            action=method.lower(),
            target_type="admin",
            target_id=path,
            details={
                "status_code": status,
                "duration_ms": duration_ms,
                "correlation_id": get_correlation_id(),
                "request_id": get_request_id(),
            }
        )

    def _log_access(self, path: str, method: str, user_id: str, org_id: str, status: int, duration_ms: float):
        """Log data access."""
        if status and status >= 400:
            return

        action = {"GET": "read", "POST": "write", "PUT": "write", "PATCH": "write", "DELETE": "delete"}.get(method, "unknown")
        resource_type = path.split("/")[2] if len(path.split("/")) > 2 else "unknown"

        audit_logger.data_access(
            user_id=user_id or "unknown",
            org_id=org_id or "unknown",
            resource_type=resource_type.rstrip("s"),
            resource_id=path,
            action=action,
            details={
                "status_code": status,
                "duration_ms": duration_ms,
            }
        )


def create_audit_middleware(
    audit_paths: Optional[Set[str]] = None,
    excluded_paths: Optional[Set[str]] = None,
    log_bodies: bool = False,
) -> Callable[[ASGIApp], AuditMiddleware]:
    """Factory function to create audit middleware with custom paths."""
    def middleware(app: ASGIApp) -> AuditMiddleware:
        return AuditMiddleware(
            app=app,
            audit_paths=audit_paths,
            excluded_paths=excluded_paths,
            log_bodies=log_bodies,
        )
    return middleware