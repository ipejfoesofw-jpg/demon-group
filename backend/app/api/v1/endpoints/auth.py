"""Authentication endpoints."""
import hashlib
import secrets
from datetime import datetime, timezone, timedelta
from typing import Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    create_csrf_token,
    verify_csrf_token,
    set_auth_cookies,
    clear_auth_cookies,
    get_current_user,
    get_current_active_user,
)
from app.models.user import User, RefreshToken, Organization, OrganizationMember, UserRole

router = APIRouter()


# Schemas
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=12, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=100)
    organization_name: Optional[str] = Field(None, min_length=1, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    remember_me: bool = False


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class OrganizationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    slug: Optional[str] = Field(None, min_length=1, max_length=50)


class OrganizationResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: RegisterRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user and optionally create an organization."""
    # Check if user exists
    result = await db.execute(select(User).where(User.email == request.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Create user
    hashed_password = get_password_hash(request.password)
    user = User(
        email=request.email,
        hashed_password=hashed_password,
        full_name=request.full_name,
    )
    db.add(user)
    await db.flush()

    # Create organization if provided
    organization = None
    if request.organization_name:
        slug = request.organization_name.lower().replace(" ", "-")[:50]
        # Ensure unique slug
        result = await db.execute(select(Organization).where(Organization.slug == slug))
        if result.scalar_one_or_none():
            slug = f"{slug}-{user.id.hex[:8]}"

        organization = Organization(
            name=request.organization_name,
            slug=slug,
            owner_id=user.id,
        )
        db.add(organization)
        await db.flush()

        # Add user as owner
        membership = OrganizationMember(
            user_id=user.id,
            organization_id=organization.id,
            role=OrganizationRole.OWNER,
        )
        db.add(membership)

    await db.commit()

    # Create tokens
    access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        roles=[user.role.value],
        org_id=str(organization.id) if organization else None,
    )
    refresh_token = create_refresh_token(
        user_id=str(user.id),
        email=user.email,
        roles=[user.role.value],
        org_id=str(organization.id) if organization else None,
    )

    # Store refresh token (hash with SHA256)
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    refresh_token_obj = RefreshToken(
        user_id=user.id,
        jti=str(uuid4()),
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(refresh_token_obj)
    await db.commit()

    # Generate CSRF token
    csrf_token = secrets.token_urlsafe(32)

    # Set cookies
    set_auth_cookies(response, access_token, refresh_token, csrf_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
):
    """Login with email and password."""
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )

    # Get user's default organization
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember)
        .where(OrganizationMember.user_id == user.id, Organization.is_active == True)
        .limit(1)
    )
    organization = result.scalar_one_or_none()

    # Update last login
    user.last_login = datetime.now(timezone.utc)
    await db.commit()

    # Prepare roles and permissions
    roles = [user.role.value]
    permissions = user.permissions or []

    # Create tokens
    access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        roles=roles,
        org_id=str(organization.id) if organization else None,
        permissions=permissions,
    )
    refresh_token = create_refresh_token(
        user_id=str(user.id),
        email=user.email,
        roles=roles,
        org_id=str(organization.id) if organization else None,
    )

    # Generate CSRF token
    csrf_token = secrets.token_urlsafe(32)

    # Store refresh token (hash with SHA256 like API keys)
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    jti = str(uuid4())
    refresh_token_obj = RefreshToken(
        user_id=user.id,
        jti=jti,
        token_hash=token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(refresh_token_obj)
    await db.commit()

    # Set cookies
    set_auth_cookies(response, access_token, refresh_token, csrf_token)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout")
async def logout(
    response: Response,
    request: Request,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Logout and revoke refresh token."""
    # Get refresh token from cookie
    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        token_hash = get_password_hash(refresh_token)
        result = await db.execute(
            select(RefreshToken).where(
                RefreshToken.user_id == current_user.id,
                RefreshToken.token_hash == token_hash,
                RefreshToken.revoked_at.is_(None),
            )
        )
        token_obj = result.scalar_one_or_none()
        if token_obj:
            token_obj.revoked_at = datetime.now(timezone.utc)
            await db.commit()

    clear_auth_cookies(response)
    return {"message": "Logged out successfully"}


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    response: Response,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    """Refresh access token using refresh token."""
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token not found",
        )

    # Decode and verify
    try:
        payload = decode_token(refresh_token)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    # Verify it's a refresh token
    if payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type",
        )

    user_id = UUID(payload.sub)

    # Check token in database (hash with SHA256)
    token_hash = hashlib.sha256(refresh_token.encode()).hexdigest()
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.user_id == user_id,
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked_at.is_(None),
            RefreshToken.expires_at > datetime.now(timezone.utc),
        )
    )
    token_obj = result.scalar_one_or_none()
    if not token_obj:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token revoked or not found",
        )

    # Get user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    # Get organization
    result = await db.execute(
        select(Organization)
        .join(OrganizationMember)
        .where(OrganizationMember.user_id == user.id, Organization.is_active == True)
        .limit(1)
    )
    organization = result.scalar_one_or_none()

    # Create new tokens (rotate refresh token)
    roles = [user.role.value]
    permissions = user.permissions or []
    new_access_token = create_access_token(
        user_id=str(user.id),
        email=user.email,
        roles=roles,
        org_id=str(organization.id) if organization else None,
        permissions=permissions,
    )
    new_refresh_token = create_refresh_token(
        user_id=str(user.id),
        email=user.email,
        roles=roles,
        org_id=str(organization.id) if organization else None,
    )

    # Revoke old refresh token
    token_obj.revoked_at = datetime.now(timezone.utc)

    # Store new refresh token (hash with SHA256)
    new_token_hash = hashlib.sha256(new_refresh_token.encode()).hexdigest()
    new_refresh_token_obj = RefreshToken(
        user_id=user.id,
        jti=str(uuid4()),
        token_hash=new_token_hash,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    db.add(new_refresh_token_obj)
    await db.commit()

    # Generate new CSRF token
    new_csrf_token = secrets.token_urlsafe(32)

    # Set cookies
    set_auth_cookies(response, new_access_token, new_refresh_token, new_csrf_token)

    return TokenResponse(
        access_token=new_access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_active_user),
):
    """Get current user information."""
    return current_user


@router.post("/csrf", response_model=dict)
async def get_csrf_token(
    response: Response,
    current_user: User = Depends(get_current_active_user),
):
    """Get CSRF token for forms."""
    csrf_token = create_csrf_token(current_user.id)
    response.set_cookie(
        key="csrf_token",
        value=csrf_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=3600,
    )
    return {"csrf_token": csrf_token}


@router.post("/verify-csrf")
async def verify_csrf(
    csrf_token: str,
    current_user: User = Depends(get_current_active_user),
):
    """Verify CSRF token."""
    if not verify_csrf_token(csrf_token, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token",
        )
    return {"valid": True}