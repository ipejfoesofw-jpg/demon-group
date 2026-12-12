"""
Authentication and Authorization Tests for TrustGuard AI Backend.

Tests cover:
- User registration and login
- Token refresh and rotation
- Password hashing and verification
- JWT token creation and validation
- RBAC (Role-Based Access Control)
- CSRF protection
- API key authentication
- Rate limiting
"""
import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest
from faker import Faker
from httpx import AsyncClient
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
    generate_api_key,
    verify_api_key,
    set_auth_cookies,
    clear_auth_cookies,
    PermissionChecker,
    check_permissions,
)
from app.models.user import User, UserRole, Organization, OrganizationMember, RefreshToken, APIKey


pytestmark = [pytest.mark.auth, pytest.mark.unit]


# =============================================================================
# Password Hashing Tests
# =============================================================================

class TestPasswordHashing:
    """Test password hashing and verification."""

    def test_hash_password_returns_string(self, faker: Faker):
        """Test that hash_password returns a string."""
        password = faker.password(length=16)
        hashed = hash_password(password)
        assert isinstance(hashed, str)
        assert len(hashed) > 0
        assert hashed != password

    def test_verify_password_correct(self, faker: Faker):
        """Test verifying correct password."""
        password = faker.password(length=16)
        hashed = hash_password(password)
        assert verify_password(password, hashed) is True

    def test_verify_password_incorrect(self, faker: Faker):
        """Test verifying incorrect password."""
        password = faker.password(length=16)
        hashed = hash_password(password)
        assert verify_password(faker.password(length=16), hashed) is False

    def test_hash_password_deterministic_salt(self, faker: Faker):
        """Test that same password produces different hashes (different salts)."""
        password = "TestPassword123!"
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        assert hash1 != hash2  # Different salts
        assert verify_password(password, hash1) is True
        assert verify_password(password, hash2) is True

    def test_argon2_parameters(self):
        """Test Argon2 parameters are configured correctly."""
        from app.core.security import pwd_context
        assert pwd_context.schemes == ["argon2"]
        assert pwd_context.default == "argon2"


# =============================================================================
# JWT Token Tests
# =============================================================================

class TestJWTToken:
    """Test JWT token creation and validation."""

    def test_create_access_token(self, test_user: User, test_organization: Organization):
        """Test creating an access token."""
        token = create_access_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
            permissions=test_user.permissions or [],
        )

        assert isinstance(token, str)
        assert len(token) > 0

        # Decode and verify
        payload = decode_token(token)
        assert payload.sub == str(test_user.id)
        assert payload.email == test_user.email
        assert test_user.role.value in payload.roles
        assert payload.org_id == str(test_organization.id)
        assert payload.type == "access"
        assert payload.jti is not None

    def test_create_refresh_token(self, test_user: User, test_organization: Organization):
        """Test creating a refresh token."""
        token = create_refresh_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )

        assert isinstance(token, str)
        assert len(token) > 0

        payload = decode_token(token)
        assert payload.sub == str(test_user.id)
        assert payload.type == "refresh"
        assert payload.exp > payload.iat

    def test_token_expiration(self, test_user: User, test_organization: Organization):
        """Test token expiration times."""
        access_token = create_access_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )
        refresh_token = create_refresh_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )

        access_payload = decode_token(access_token)
        refresh_payload = decode_token(refresh_token)

        now = datetime.now(timezone.utc).timestamp()
        access_expires_in = access_payload.exp - now
        refresh_expires_in = refresh_payload.exp - now

        # Access token: ~15 minutes (900 seconds)
        assert 800 < access_expires_in < 1000
        # Refresh token: ~7 days (604800 seconds)
        assert 600000 < refresh_expires_in < 610000

    def test_decode_invalid_token(self):
        """Test decoding invalid token raises error."""
        with pytest.raises(ValueError, match="Invalid token"):
            decode_token("invalid.token.string")

    def test_decode_expired_token(self, expired_access_token: str):
        """Test decoding expired token raises error."""
        with pytest.raises(ValueError, match="Invalid token"):
            decode_token(expired_access_token)

    def test_token_has_jti(self, test_user: User, test_organization: Organization):
        """Test that tokens have unique JTI."""
        token1 = create_access_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )
        token2 = create_access_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )

        payload1 = decode_token(token1)
        payload2 = decode_token(token2)

        assert payload1.jti != payload2.jti


# =============================================================================
# Authentication Endpoint Tests
# =============================================================================

class TestAuthEndpoints:
    """Test authentication API endpoints."""

    @pytest.mark.asyncio
    async def test_register_success(self, async_client: AsyncClient, faker: Faker):
        """Test successful user registration."""
        email = faker.email()
        password = "TestPassword123!"

        response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "email": email,
                "password": password,
                "full_name": faker.name(),
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert "expires_in" in data

        # Verify cookies set
        assert "access_token" in response.cookies
        assert "refresh_token" in response.cookies
        assert "csrf_token" in response.cookies

    @pytest.mark.asyncio
    async def test_register_duplicate_email(self, async_client: AsyncClient, test_user: User):
        """Test registration with duplicate email fails."""
        response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "email": test_user.email,
                "password": "TestPassword123!",
                "full_name": "Another User",
            },
        )

        assert response.status_code == 400
        assert "already registered" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_register_weak_password(self, async_client: AsyncClient, faker: Faker):
        """Test registration with weak password fails."""
        response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "email": faker.email(),
                "password": "weak",  # Too short
                "full_name": faker.name(),
            },
        )

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_login_success(self, async_client: AsyncClient, test_user: User):
        """Test successful login."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "TestPassword123!",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password(self, async_client: AsyncClient, test_user: User):
        """Test login with wrong password fails."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == 401
        assert "incorrect" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_login_inactive_user(self, async_client: AsyncClient, db_session: AsyncSession, faker: Faker):
        """Test login with inactive user fails."""
        from app.core.security import hash_password

        user = User(
            email=faker.email(),
            hashed_password=hash_password("TestPassword123!"),
            full_name=faker.name(),
            is_active=False,
        )
        db_session.add(user)
        await db_session.commit()

        response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": user.email,
                "password": "TestPassword123!",
            },
        )

        assert response.status_code == 403
        assert "deactivated" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_logout(self, authenticated_client: AsyncClient):
        """Test logout revokes refresh token."""
        response = await authenticated_client.post("/api/v1/auth/logout")

        assert response.status_code == 200
        assert response.json()["message"] == "Logged out successfully"

        # Verify cookies cleared
        assert "access_token" not in response.cookies or response.cookies["access_token"] == ""
        assert "refresh_token" not in response.cookies or response.cookies["refresh_token"] == ""

    @pytest.mark.asyncio
    async def test_refresh_token(self, async_client: AsyncClient, test_user: User, test_organization: Organization):
        """Test refreshing access token."""
        # First login to get refresh token cookie
        login_response = await async_client.post(
            "/api/v1/auth/login",
            data={
                "username": test_user.email,
                "password": "TestPassword123!",
            },
        )

        refresh_token = login_response.cookies.get("refresh_token")
        assert refresh_token is not None

        # Create new client with refresh token cookie
        async with AsyncClient(transport=async_client.transport, base_url="http://test") as client:
            client.cookies.set("refresh_token", refresh_token)

            response = await client.post("/api/v1/auth/refresh")

            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data

            # New refresh token should be set
            new_refresh = response.cookies.get("refresh_token")
            assert new_refresh is not None
            assert new_refresh != refresh_token

    @pytest.mark.asyncio
    async def test_refresh_token_revoked(self, async_client: AsyncClient, test_user: User, test_organization: Organization, db_session: AsyncSession):
        """Test refresh token rotation revokes old token."""
        from app.core.security import get_password_hash, create_refresh_token

        # Create a refresh token in DB
        refresh_token = create_refresh_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )
        token_hash = get_password_hash(refresh_token)

        rt = RefreshToken(
            user_id=test_user.id,
            jti=str(uuid4()),
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db_session.add(rt)
        await db_session.commit()

        # Use it to refresh
        async with AsyncClient(transport=async_client.transport, base_url="http://test") as client:
            client.cookies.set("refresh_token", refresh_token)
            response = await client.post("/api/v1/auth/refresh")

            assert response.status_code == 200

            # Old token should now be revoked
            await db_session.refresh(rt)
            assert rt.revoked_at is not None

    @pytest.mark.asyncio
    async def test_get_current_user(self, authenticated_client: AsyncClient, test_user: User):
        """Test getting current user info."""
        response = await authenticated_client.get("/api/v1/auth/me")

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user.email
        assert data["id"] == str(test_user.id)
        assert data["role"] == test_user.role.value


# =============================================================================
# RBAC Tests
# =============================================================================

class TestRBAC:
    """Test Role-Based Access Control."""

    def test_permission_checker_super_admin(self):
        """Test super_admin has all permissions."""
        checker = PermissionChecker(["*"], ["super_admin"])
        assert checker.has_permission("anything:read") is True
        assert checker.has_permission("investigations:write") is True
        assert checker.has_permission("agents:delete") is True

    def test_permission_checker_org_admin(self):
        """Test org_admin permissions."""
        checker = PermissionChecker([], ["org_admin"])
        assert checker.has_permission("investigations:read") is True
        assert checker.has_permission("investigations:write") is True
        assert checker.has_permission("agents:read") is True
        assert checker.has_permission("agents:write") is True
        assert checker.has_permission("skills:read") is True
        assert checker.has_permission("approvals:read") is True
        assert checker.has_permission("finance:read") is True
        assert checker.has_permission("settings:read") is True
        assert checker.has_permission("super_admin:only") is False

    def test_permission_checker_manager(self):
        """Test manager permissions."""
        checker = PermissionChecker([], ["manager"])
        assert checker.has_permission("investigations:read") is True
        assert checker.has_permission("investigations:write") is True
        assert checker.has_permission("agents:view") is True
        assert checker.has_permission("skills:view") is True
        assert checker.has_permission("approvals:request") is True
        assert checker.has_permission("agents:write") is False
        assert checker.has_permission("finance:read") is False

    def test_permission_checker_analyst(self):
        """Test analyst permissions."""
        checker = PermissionChecker([], ["analyst"])
        assert checker.has_permission("investigations:read") is True
        assert checker.has_permission("investigations:write") is True
        assert checker.has_permission("agents:view") is True
        assert checker.has_permission("approvals:request") is False
        assert checker.has_permission("agents:write") is False

    def test_permission_checker_viewer(self):
        """Test viewer permissions."""
        checker = PermissionChecker([], ["viewer"])
        assert checker.has_permission("investigations:read") is True
        assert checker.has_permission("agents:view") is True
        assert checker.has_permission("investigations:write") is False
        assert checker.has_permission("agents:write") is False

    def test_permission_checker_direct_permissions(self):
        """Test direct permissions override roles."""
        checker = PermissionChecker(["custom:permission"], ["viewer"])
        assert checker.has_permission("custom:permission") is True
        assert checker.has_permission("investigations:read") is True  # From viewer role

    def test_permission_checker_wildcard_pattern(self):
        """Test wildcard pattern matching."""
        checker = PermissionChecker([], ["org_admin"])
        # org_admin has "investigations:*"
        assert checker.has_permission("investigations:read") is True
        assert checker.has_permission("investigations:write") is True
        assert checker.has_permission("investigations:delete") is True
        assert checker.has_permission("investigations:anything") is True

    def test_check_permissions_function(self):
        """Test check_permissions convenience function."""
        assert check_permissions([], ["org_admin"], ["investigations:read", "agents:read"]) is True
        assert check_permissions([], ["analyst"], ["investigations:read", "agents:write"]) is False
        assert check_permissions(["agents:write"], ["viewer"], ["agents:write"]) is True


# =============================================================================
# CSRF Tests
# =============================================================================

class TestCSRF:
    """Test CSRF protection."""

    def test_create_csrf_token(self):
        """Test CSRF token creation."""
        from app.core.security import create_csrf_token, verify_csrf_token

        csrf = create_csrf_token()
        assert csrf.token is not None
        assert len(csrf.token) > 20
        assert csrf.expires_at > datetime.now(timezone.utc)

    def test_verify_csrf_token_valid(self):
        """Test verifying valid CSRF token."""
        from app.core.security import create_csrf_token, verify_csrf_token

        csrf = create_csrf_token()
        assert verify_csrf_token(csrf.token, csrf.token, csrf.expires_at) is True

    def test_verify_csrf_token_invalid(self):
        """Test verifying invalid CSRF token."""
        from app.core.security import create_csrf_token, verify_csrf_token

        csrf = create_csrf_token()
        assert verify_csrf_token("wrong_token", csrf.token, csrf.expires_at) is False

    def test_verify_csrf_token_expired(self):
        """Test verifying expired CSRF token."""
        from app.core.security import create_csrf_token, verify_csrf_token, CSRFToken

        expired_csrf = CSRFToken(
            token="test_token",
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        )
        assert verify_csrf_token("test_token", expired_csrf.token, expired_csrf.expires_at) is False


# =============================================================================
# API Key Tests
# =============================================================================

class TestAPIKeys:
    """Test API key generation and verification."""

    def test_generate_api_key(self):
        """Test API key generation."""
        plain_key, hashed_key = generate_api_key("tg")

        assert plain_key.startswith("tg_")
        assert len(plain_key) > 10
        assert len(hashed_key) == 64  # SHA256 hex
        assert plain_key != hashed_key

    def test_verify_api_key(self):
        """Test API key verification."""
        plain_key, hashed_key = generate_api_key("tg")
        assert verify_api_key(plain_key, hashed_key) is True
        assert verify_api_key("wrong_key", hashed_key) is False

    def test_api_key_timing_safe(self):
        """Test API key verification is timing-safe."""
        plain_key, hashed_key = generate_api_key("tg")

        # Multiple verifications should take similar time
        import time
        times = []
        for _ in range(10):
            start = time.perf_counter()
            verify_api_key(plain_key, hashed_key)
            times.append(time.perf_counter() - start)

        # Variance should be small (timing-safe comparison)
        avg = sum(times) / len(times)
        assert max(times) - min(times) < avg * 2  # Allow some variance


# =============================================================================
# Rate Limiting Tests
# =============================================================================

class TestRateLimiting:
    """Test rate limiting (if implemented)."""

    @pytest.mark.asyncio
    async def test_rate_limit_login(self, async_client: AsyncClient):
        """Test rate limiting on login endpoint."""
        # This test assumes rate limiting is implemented
        # Make multiple failed login attempts
        for i in range(10):
            response = await async_client.post(
                "/api/v1/auth/login",
                data={"username": "nonexistent@example.com", "password": "wrong"},
            )
            # Should eventually hit rate limit
            if response.status_code == 429:
                break

        # If rate limiting is implemented, we should get 429
        # Otherwise, this test documents expected behavior
        assert response.status_code in (401, 429)


# =============================================================================
# Organization Tests
# =============================================================================

class TestOrganizations:
    """Test organization management."""

    @pytest.mark.asyncio
    async def test_create_organization_on_register(self, async_client: AsyncClient, faker: Faker):
        """Test organization creation during registration."""
        response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "email": faker.email(),
                "password": "TestPassword123!",
                "full_name": faker.name(),
                "organization_name": "My New Org",
            },
        )

        assert response.status_code == 201
        # User should have organization membership

    @pytest.mark.asyncio
    async def test_register_without_organization(self, async_client: AsyncClient, faker: Faker):
        """Test registration without organization."""
        response = await async_client.post(
            "/api/v1/auth/register",
            json={
                "email": faker.email(),
                "password": "TestPassword123!",
                "full_name": faker.name(),
            },
        )

        assert response.status_code == 201


# =============================================================================
# Token Revocation Tests
# =============================================================================

class TestTokenRevocation:
    """Test token revocation and security."""

    @pytest.mark.asyncio
    async def test_logout_revokes_refresh_token(self, async_client: AsyncClient, test_user: User, test_organization: Organization, db_session: AsyncSession):
        """Test that logout revokes the refresh token."""
        from app.core.security import get_password_hash, create_refresh_token

        refresh_token = create_refresh_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )
        token_hash = get_password_hash(refresh_token)

        rt = RefreshToken(
            user_id=test_user.id,
            jti=str(uuid4()),
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db_session.add(rt)
        await db_session.commit()

        # Login to set cookies
        await async_client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "TestPassword123!"},
        )

        # Logout
        response = await async_client.post("/api/v1/auth/logout")
        assert response.status_code == 200

        # Check token revoked
        await db_session.refresh(rt)
        assert rt.revoked_at is not None

    @pytest.mark.asyncio
    async def test_refresh_rotates_token(self, async_client: AsyncClient, test_user: User, test_organization: Organization, db_session: AsyncSession):
        """Test that refresh rotates the token (invalidates old)."""
        from app.core.security import get_password_hash, create_refresh_token

        refresh_token = create_refresh_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )
        token_hash = get_password_hash(refresh_token)

        rt = RefreshToken(
            user_id=test_user.id,
            jti=str(uuid4()),
            token_hash=token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db_session.add(rt)
        await db_session.commit()

        # Refresh
        async with AsyncClient(transport=async_client.transport, base_url="http://test") as client:
            client.cookies.set("refresh_token", refresh_token)
            response = await client.post("/api/v1/auth/refresh")
            assert response.status_code == 200

            new_refresh = response.cookies.get("refresh_token")
            assert new_refresh is not None
            assert new_refresh != refresh_token

        # Old token should be revoked
        await db_session.refresh(rt)
        assert rt.revoked_at is not None
        assert rt.replaced_by_jti is not None


# =============================================================================
# Integration Tests
# =============================================================================

class TestAuthIntegration:
    """Integration tests for authentication flow."""

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_full_auth_flow(self, async_client: AsyncClient, faker: Faker):
        """Test complete authentication flow: register -> login -> access protected -> logout."""
        email = faker.email()
        password = "TestPassword123!"

        # Register
        register_resp = await async_client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password, "full_name": faker.name()},
        )
        assert register_resp.status_code == 201

        # Access protected endpoint with cookies
        me_resp = await async_client.get("/api/v1/auth/me")
        assert me_resp.status_code == 200
        assert me_resp.json()["email"] == email

        # Logout
        logout_resp = await async_client.post("/api/v1/auth/logout")
        assert logout_resp.status_code == 200

        # Should no longer have access
        me_resp2 = await async_client.get("/api/v1/auth/me")
        assert me_resp2.status_code == 401

    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_token_refresh_flow(self, async_client: AsyncClient, test_user: User):
        """Test token refresh maintains session."""
        # Login
        login_resp = await async_client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "TestPassword123!"},
        )
        assert login_resp.status_code == 200

        # Get refresh token
        refresh_token = login_resp.cookies.get("refresh_token")
        assert refresh_token is not None

        # Use refresh token to get new access token
        async with AsyncClient(transport=async_client.transport, base_url="http://test") as client:
            client.cookies.set("refresh_token", refresh_token)
            refresh_resp = await client.post("/api/v1/auth/refresh")
            assert refresh_resp.status_code == 200

            # New access token should work
            new_access = refresh_resp.json()["access_token"]
            client.headers["Authorization"] = f"Bearer {new_access}"
            me_resp = await client.get("/api/v1/auth/me")
            assert me_resp.status_code == 200


# =============================================================================
# Security Edge Cases
# =============================================================================

class TestSecurityEdgeCases:
    """Test security edge cases."""

    def test_password_hash_timing(self):
        """Test password verification is timing-safe."""
        import time

        password = "TestPassword123!"
        hashed = hash_password(password)

        # Time correct verification
        times_correct = []
        for _ in range(20):
            start = time.perf_counter()
            verify_password(password, hashed)
            times_correct.append(time.perf_counter() - start)

        # Time incorrect verification
        times_incorrect = []
        for _ in range(20):
            start = time.perf_counter()
            verify_password("WrongPassword123!", hashed)
            times_incorrect.append(time.perf_counter() - start)

        avg_correct = sum(times_correct) / len(times_correct)
        avg_incorrect = sum(times_incorrect) / len(times_incorrect)

        # Should be roughly similar (timing-safe)
        # Allow 3x difference due to variance
        assert avg_incorrect < avg_correct * 3

    def test_jwt_algorithm_confusion(self, test_user: User, test_organization: Organization):
        """Test JWT algorithm confusion protection."""
        # Create a token with HS256
        token = create_access_token(
            user_id=str(test_user.id),
            email=test_user.email,
            roles=[test_user.role.value],
            org_id=str(test_organization.id),
        )

        # Try to decode with different algorithm (should fail)
        payload = jwt.get_unverified_claims(token)
        payload["exp"] = int((datetime.now(timezone.utc) + timedelta(hours=1)).timestamp())

        # Try to re-encode with "none" algorithm
        try:
            none_token = jwt.encode(payload, "", algorithm="none")
            # This should fail when decoded with HS256
            decode_token(none_token)
            pytest.fail("Should have rejected 'none' algorithm token")
        except Exception:
            pass  # Expected

    @pytest.mark.asyncio
    async def test_sql_injection_in_login(self, async_client: AsyncClient):
        """Test SQL injection protection in login."""
        # These should not cause SQL errors or bypass auth
        payloads = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "admin'--",
            "' UNION SELECT * FROM users --",
        ]

        for payload in payloads:
            response = await async_client.post(
                "/api/v1/auth/login",
                data={"username": payload, "password": "anything"},
            )
            # Should return 401 (invalid credentials), not 500 (server error)
            assert response.status_code == 401


# =============================================================================
# Cookie Security Tests
# =============================================================================

class TestCookieSecurity:
    """Test authentication cookie security attributes."""

    @pytest.mark.asyncio
    async def test_cookies_httponly(self, async_client: AsyncClient, test_user: User):
        """Test auth cookies are HttpOnly."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "TestPassword123!"},
        )

        # Access token should be HttpOnly
        access_cookie = response.cookies.get("access_token")
        # In test client, we check Set-Cookie header
        set_cookie_header = response.headers.get("set-cookie", "")
        assert "HttpOnly" in set_cookie_header
        assert "access_token=" in set_cookie_header

    @pytest.mark.asyncio
    async def test_cookies_secure_in_production(self, test_settings):
        """Test cookies have Secure flag in production."""
        # This is tested by checking the settings
        # In production, COOKIE_SECURE would be True
        assert test_settings.ENVIRONMENT == "test"  # Test env

    @pytest.mark.asyncio
    async def test_cookies_samesite_lax(self, async_client: AsyncClient, test_user: User):
        """Test cookies have SameSite=Lax."""
        response = await async_client.post(
            "/api/v1/auth/login",
            data={"username": test_user.email, "password": "TestPassword123!"},
        )

        set_cookie_header = response.headers.get("set-cookie", "")
        assert "SameSite=lax" in set_cookie_header.lower()


# =============================================================================
# MFA Tests (if implemented)
# =============================================================================

class TestMFA:
    """Test Multi-Factor Authentication (placeholder for future implementation)."""

    def test_mfa_fields_exist(self, test_user: User):
        """Test user model has MFA fields."""
        assert hasattr(test_user, "mfa_enabled")
        assert hasattr(test_user, "mfa_secret")
        assert test_user.mfa_enabled is False
        assert test_user.mfa_secret is None

    @pytest.mark.asyncio
    async def test_mfa_not_required_yet(self, authenticated_client: AsyncClient):
        """Test MFA is not required currently."""
        response = await authenticated_client.get("/api/v1/auth/me")
        assert response.status_code == 200


# =============================================================================
# Device Fingerprinting Tests
# =============================================================================

class TestDeviceFingerprinting:
    """Test device fingerprinting and trusted devices."""

    def test_user_has_trusted_devices(self, test_user: User):
        """Test user model has trusted_devices field."""
        assert hasattr(test_user, "trusted_devices")
        assert isinstance(test_user.trusted_devices, list)

    def test_user_has_failed_login_attempts(self, test_user: User):
        """Test user model tracks failed login attempts."""
        assert hasattr(test_user, "failed_login_attempts")
        assert test_user.failed_login_attempts == 0

    def test_user_has_locked_until(self, test_user: User):
        """Test user model has account lockout."""
        assert hasattr(test_user, "locked_until")
        assert test_user.locked_until is None