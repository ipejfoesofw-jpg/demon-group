"""Security utilities: password hashing, JWT, CSRF, API keys."""
import secrets
import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, List, TYPE_CHECKING
from uuid import uuid4, UUID

from passlib.context import CryptContext
from jose import jwt, JWTError
from pydantic import BaseModel
from fastapi import Depends, Response, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import settings
from app.core.database import get_db

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.company import Employee, EmployeeStatus, ProjectEmployee


# Password hashing with Argon2id
pwd_context = CryptContext(
    schemes=["argon2"],
    default="argon2",
    argon2__memory_cost=settings.ARGON2_MEMORY_COST,
    argon2__time_cost=settings.ARGON2_TIME_COST,
    argon2__parallelism=settings.ARGON2_PARALLELISM,
    argon2__hash_len=settings.ARGON2_HASH_LEN,
    argon2__salt_len=settings.ARGON2_SALT_LEN,
)


class TokenData(BaseModel):
    """JWT token payload."""
    sub: str  # user_id
    email: str
    roles: List[str]
    org_id: Optional[str] = None
    permissions: List[str] = []
    exp: int
    iat: int
    jti: str  # JWT ID for revocation
    type: str  # "access" or "refresh"


class CSRFToken(BaseModel):
    """CSRF token data."""
    token: str
    expires_at: datetime


def hash_password(password: str) -> str:
    """Hash a password using Argon2id."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(
    user_id: str,
    email: str,
    roles: List[str],
    org_id: Optional[str] = None,
    permissions: Optional[List[str]] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a JWT access token."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    iat = datetime.now(timezone.utc)
    jti = str(uuid4())

    to_encode = {
        "sub": user_id,
        "email": email,
        "roles": roles,
        "org_id": org_id,
        "permissions": permissions or [],
        "exp": int(expire.timestamp()),
        "iat": int(iat.timestamp()),
        "jti": jti,
        "type": "access",
    }

    # In production, use RS256 with private key from Vault
    # For dev, use HS256 with secret key
    if settings.ENVIRONMENT == "production":
        # TODO: Load private key from Vault
        encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    else:
        encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")

    return encoded


def create_refresh_token(
    user_id: str,
    email: str,
    roles: List[str],
    org_id: Optional[str] = None,
) -> str:
    """Create a JWT refresh token."""
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    iat = datetime.now(timezone.utc)
    jti = str(uuid4())

    to_encode = {
        "sub": user_id,
        "email": email,
        "roles": roles,
        "org_id": org_id,
        "permissions": [],
        "exp": int(expire.timestamp()),
        "iat": int(iat.timestamp()),
        "jti": jti,
        "type": "refresh",
    }

    encoded = jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return encoded


def decode_token(token: str) -> TokenData:
    """Decode and validate a JWT token."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=["HS256"],  # In production: ["RS256"]
            options={"verify_aud": False},
        )
        return TokenData(**payload)
    except JWTError as e:
        raise ValueError(f"Invalid token: {e}")


def create_csrf_token() -> CSRFToken:
    """Generate a new CSRF token."""
    token = secrets.token_urlsafe(32)
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
    return CSRFToken(token=token, expires_at=expires_at)


def verify_csrf_token(token: str, stored_token: str, expires_at: datetime) -> bool:
    """Verify a CSRF token."""
    if datetime.now(timezone.utc) > expires_at:
        return False
    return hmac.compare_digest(token, stored_token)


def generate_api_key(prefix: str = "tg") -> tuple[str, str]:
    """Generate an API key and its hash.

    Returns:
        tuple: (plain_key, hashed_key)
    """
    plain_key = f"{prefix}_{secrets.token_urlsafe(32)}"
    hashed_key = hashlib.sha256(plain_key.encode()).hexdigest()
    return plain_key, hashed_key


def verify_api_key(plain_key: str, hashed_key: str) -> bool:
    """Verify an API key against its hash."""
    computed_hash = hashlib.sha256(plain_key.encode()).hexdigest()
    return hmac.compare_digest(computed_hash, hashed_key)


def get_password_hash(password: str) -> str:
    """Alias for hash_password for compatibility."""
    return hash_password(password)


def verify_password_hash(password: str, hashed: str) -> bool:
    """Alias for verify_password for compatibility."""
    return verify_password(password, hashed)


# Permission checking
class PermissionChecker:
    """Check if user has required permissions."""

    def __init__(self, user_permissions: List[str], user_roles: List[str]):
        self.permissions = set(user_permissions)
        self.roles = set(user_roles)
        # Role implies permissions
        self._role_permissions = {
            "super_admin": {"*"},
            "org_admin": {"investigations:*", "agents:*", "skills:*", "approvals:*", "marketing:*", "finance:*", "settings:*"},
            "manager": {"investigations:read", "investigations:write", "agents:view", "skills:view", "approvals:request"},
            "analyst": {"investigations:read", "investigations:write", "agents:view"},
            "viewer": {"investigations:read", "agents:view"},
        }

    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission."""
        # Wildcard for super_admin
        if "*" in self.permissions:
            return True

        # Direct permission
        if permission in self.permissions:
            return True

        # Role-based permissions
        for role in self.roles:
            role_perms = self._role_permissions.get(role, set())
            if "*" in role_perms:
                return True
            if permission in role_perms:
                return True
            # Check wildcard patterns (e.g., investigations:*)
            for rp in role_perms:
                if rp.endswith("*") and permission.startswith(rp[:-1]):
                    return True

        return False

    def has_any_permission(self, permissions: List[str]) -> bool:
        """Check if user has any of the given permissions."""
        return any(self.has_permission(p) for p in permissions)

    def has_all_permissions(self, permissions: List[str]) -> bool:
        """Check if user has all of the given permissions."""
        return all(self.has_permission(p) for p in permissions)


def check_permissions(user_permissions: List[str], user_roles: List[str], required: List[str]) -> bool:
    """Convenience function to check permissions."""
    checker = PermissionChecker(user_permissions, user_roles)
    return checker.has_all_permissions(required)


def require_permission(permission: str):
    """FastAPI dependency to require a specific permission.

    Usage:
        @router.get("/resource")
        async def get_resource(current_user: User = Depends(require_permission("resource:read"))):
            ...
    """
    async def permission_checker(
        current_user: "User" = Depends(get_current_active_user),
    ) -> "User":
        checker = PermissionChecker(current_user.permissions, [current_user.role.value])
        if not checker.has_permission(permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission} required",
            )
        return current_user

    return permission_checker


def require_any_permission(permissions: List[str]):
    """FastAPI dependency to require any of the given permissions."""
    async def permission_checker(
        current_user: "User" = Depends(get_current_active_user),
    ) -> "User":
        checker = PermissionChecker(current_user.permissions, [current_user.role.value])
        if not checker.has_any_permission(permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: one of {permissions} required",
            )
        return current_user

    return permission_checker


def require_all_permissions(permissions: List[str]):
    """FastAPI dependency to require all of the given permissions."""
    async def permission_checker(
        current_user: "User" = Depends(get_current_active_user),
    ) -> "User":
        checker = PermissionChecker(current_user.permissions, [current_user.role.value])
        if not checker.has_all_permissions(permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: all of {permissions} required",
            )
        return current_user

    return permission_checker


# Project isolation permission helpers
async def check_project_access(
    user: "User",
    project_id: UUID,
    required_permission: str,
    db: AsyncSession,
) -> bool:
    """
    Check if user has access to a project with a specific permission.

    Project isolation rules:
    - User must be assigned to the project (ProjectEmployee)
    - User's project_permissions must include required_permission
    - User's project_role determines base permissions
    """
    from app.models.company import ProjectEmployee
    from sqlalchemy import select

    result = await db.execute(
        select(ProjectEmployee).where(
            ProjectEmployee.project_id == project_id,
            ProjectEmployee.employee_id == user.id,  # This assumes User and Employee share ID space
            ProjectEmployee.is_active == True,
        )
    )
    assignment = result.scalar_one_or_none()

    if not assignment:
        return False

    checker = PermissionChecker(assignment.project_permissions, [assignment.project_role])
    return checker.has_permission(required_permission)


async def check_company_access(
    user: "User",
    company_id: UUID,
    required_permission: str,
    db: AsyncSession,
) -> bool:
    """
    Check if user has access to a company with a specific permission.

    Company access is determined by:
    - Employee record in the company
    - Employee's permissions and denied_permissions
    - Department director/deputy roles
    """
    from app.models.company import Employee
    from sqlalchemy import select

    result = await db.execute(
        select(Employee).where(
            Employee.company_id == company_id,
            Employee.id == user.id,  # This assumes User and Employee share ID space
            Employee.status == EmployeeStatus.ACTIVE,
        )
    )
    employee = result.scalar_one_or_none()

    if not employee:
        return False

    # Check denied permissions first
    if required_permission in employee.denied_permissions:
        return False

    checker = PermissionChecker(employee.permissions, [])
    return checker.has_permission(required_permission)


# Role-based permission matrices for DEMON GROUP
PROJECT_ROLE_PERMISSIONS = {
    "project_manager": {
        "project:read", "project:write", "project:delete",
        "task:read", "task:write", "task:delete",
        "task:assign", "task:review", "task:verify",
        "milestone:read", "milestone:write", "milestone:delete",
        "budget:read", "budget:write", "budget:delete",
        "member:read", "member:write", "member:delete",
        "verification:read", "verification:write",
        "finance:read", "finance:write",
    },
    "tech_lead": {
        "project:read",
        "task:read", "task:write", "task:assign", "task:review",
        "milestone:read", "milestone:write",
        "member:read",
        "verification:read", "verification:write",
    },
    "developer": {
        "project:read",
        "task:read", "task:write",
        "verification:read",
    },
    "designer": {
        "project:read",
        "task:read", "task:write",
    },
    "qa_engineer": {
        "project:read",
        "task:read", "task:write", "task:review",
        "verification:read", "verification:write",
    },
    "product_manager": {
        "project:read", "project:write",
        "task:read", "task:write", "task:assign",
        "milestone:read", "milestone:write",
        "member:read",
    },
    "viewer": {
        "project:read",
        "task:read",
    },
}

COMPANY_ROLE_PERMISSIONS = {
    "ceo": {"*"},
    "cto": {"company:read", "company:write", "project:*", "employee:*", "skill:*", "recruitment:*", "finance:*"},
    "cfo": {"company:read", "finance:*", "budget:*", "employee:read"},
    "coo": {"company:read", "company:write", "project:*", "employee:*", "department:*"},
    "chro": {"company:read", "employee:*", "recruitment:*", "skill:*", "department:*"},
    "ciso": {"company:read", "project:read", "verification:*", "security:*"},
    "vp_engineering": {"company:read", "project:*", "employee:read", "skill:*", "department:read"},
    "director": {"company:read", "project:read", "project:write", "employee:read", "employee:write", "department:read", "skill:read", "recruitment:read"},
    "manager": {"company:read", "project:read", "project:write", "employee:read", "skill:read", "recruitment:read"},
    "individual_contributor": {"company:read", "project:read", "task:read", "task:write", "skill:read"},
    "contractor": {"project:read", "task:read", "task:write"},
    "intern": {"project:read", "task:read", "skill:read"},
}


def get_permissions_for_project_role(role: str) -> set:
    """Get the default permissions for a project role."""
    return PROJECT_ROLE_PERMISSIONS.get(role, set())


def get_permissions_for_company_role(role: str) -> set:
    """Get the default permissions for a company role."""
    return COMPANY_ROLE_PERMISSIONS.get(role, set())


# Cookie-based authentication
def set_auth_cookies(response: Response, access_token: str, refresh_token: str, csrf_token: str) -> None:
    """Set authentication cookies on response."""
    # Access token cookie (short-lived, httpOnly)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )
    # Refresh token cookie (long-lived, httpOnly)
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        path="/",
    )
    # CSRF token cookie (accessible to JS for headers)
    response.set_cookie(
        key="csrf_token",
        value=csrf_token,
        httponly=False,
        secure=settings.ENVIRONMENT == "production",
        samesite="lax",
        max_age=3600,  # 1 hour
        path="/",
    )


def clear_auth_cookies(response: Response) -> None:
    """Clear authentication cookies."""
    response.delete_cookie(key="access_token", path="/")
    response.delete_cookie(key="refresh_token", path="/")
    response.delete_cookie(key="csrf_token", path="/")


# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)

# User dependency functions
async def get_current_user(
    token: Optional[str] = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> "User":
    """Get current user from JWT token."""
    from app.models.user import User

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    import logging
    logger = logging.getLogger(__name__)

    try:
        token_data = decode_token(token)
    except ValueError as e:
        logger.error(f"Token decode error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = token_data.sub
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_active_user(
    current_user: "User" = Depends(get_current_user),
) -> "User":
    """Get current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )
    return current_user