"""
Pytest configuration and fixtures for TrustGuard AI backend tests.

Provides:
- Async database session (test database with transactions)
- Redis test client (fakeredis)
- HTTP test client (httpx.AsyncClient)
- Authentication fixtures (tokens, users)
- Factory fixtures for test data generation
"""
import asyncio
import os
import secrets
import uuid
from collections.abc import AsyncGenerator, Generator
from datetime import datetime, timedelta, timezone
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import fakeredis.aioredis
import pytest
import pytest_asyncio
from faker import Faker
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

# Import app modules
from app.core.config import Settings, get_settings
from app.core.database import Base, get_async_session
from app.core.message_bus import MessageBus, get_message_bus
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.main import app as main_app
from app.models.agent import Agent, AgentStatus, Department, DepartmentName
from app.models.boardroom import (
    Advisor,
    AdvisorRole,
    BoardroomSession,
    BoardroomTemplate,
    BoardroomTurn,
    BoardroomVote,
    SessionStatus,
    VoteType,
)
from app.models.user import (
    APIKey,
    Organization,
    OrganizationMember,
    RefreshToken,
    User,
    UserRole,
)


# =============================================================================
# Test Settings Override
# =============================================================================

@pytest.fixture(scope="session")
def test_settings() -> Settings:
    """Create test settings with test database URLs."""
    return Settings(
        ENVIRONMENT="test",
        DEBUG=True,
        DATABASE_URL="postgresql+psycopg://trustguard:trustguard@localhost:5432/trustguard_test",
        REDIS_URL="redis://localhost:6379/1",
        SECRET_KEY="test-secret-key-for-testing-only-min-32-chars",
        ACCESS_TOKEN_EXPIRE_MINUTES=30,
        REFRESH_TOKEN_EXPIRE_DAYS=7,
        ARGON2_MEMORY_COST=1024,
        ARGON2_TIME_COST=1,
        ARGON2_PARALLELISM=1,
        CORS_ORIGINS=["http://localhost:3000"],
    )


@pytest.fixture(autouse=True)
def override_settings(test_settings: Settings) -> Generator[None, None, None]:
    """Override app settings for all tests."""
    import app.core.config as config_module
    import app.core.database as db_module
    import app.core.security as security_module

    original_get_settings = config_module.get_settings
    config_module.get_settings = lambda: test_settings
    config_module.settings = test_settings

    # Recreate engine with test settings
    db_module.engine = create_async_engine(
        test_settings.DATABASE_URL,
        poolclass=NullPool,
        echo=False,
    )
    db_module.async_session_maker = async_sessionmaker(
        db_module.engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    # Update security settings
    security_module.settings = test_settings
    security_module.pwd_context = CryptContext(
        schemes=["argon2"],
        default="argon2",
        argon2__memory_cost=test_settings.ARGON2_MEMORY_COST,
        argon2__time_cost=test_settings.ARGON2_TIME_COST,
        argon2__parallelism=test_settings.ARGON2_PARALLELISM,
        argon2__hash_len=32,
        argon2__salt_len=16,
    )

    yield

    # Restore
    config_module.get_settings = original_get_settings


# =============================================================================
# Database Fixtures
# =============================================================================

@pytest_asyncio.fixture(scope="session")
async def test_engine() -> AsyncGenerator[AsyncEngine, None]:
    """Create test database engine."""
    engine = create_async_engine(
        "postgresql+psycopg://trustguard:trustguard@localhost:5432/trustguard_test",
        poolclass=NullPool,
        echo=False,
    )

    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    # Cleanup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Create a new database session for each test with transaction rollback."""
    async with test_engine.connect() as conn:
        transaction = await conn.begin()

        # Create session bound to this connection
        session_maker = async_sessionmaker(
            bind=conn,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

        async with session_maker() as session:
            yield session

        # Rollback transaction
        await transaction.rollback()


@pytest_asyncio.fixture
async def db_session_no_rollback(test_engine: AsyncEngine) -> AsyncGenerator[AsyncSession, None]:
    """Create a database session without automatic rollback (for integration tests)."""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    async with async_session() as session:
        yield session


# =============================================================================
# Redis Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator[fakeredis.aioredis.FakeRedis, None]:
    """Create a fake Redis client for testing."""
    client = fakeredis.aioredis.FakeRedis(decode_responses=True)
    yield client
    await client.aclose()


@pytest_asyncio.fixture
async def message_bus(redis_client: fakeredis.aioredis.FakeRedis) -> AsyncGenerator[MessageBus, None]:
    """Create a message bus with fake Redis."""
    bus = MessageBus(
        redis_client=redis_client,
        stream_key="trustguard:messages:test",
        max_history=100,
        stream_max_len=1000,
    )
    await bus.start()
    yield bus
    await bus.stop()


# =============================================================================
# HTTP Client Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP test client with database dependency override."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    main_app.dependency_overrides[get_async_session] = override_get_db

    transport = ASGITransport(app=main_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

    main_app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def authenticated_client(
    async_client: AsyncClient,
    test_user: User,
    test_organization: Organization,
) -> AsyncClient:
    """Create an authenticated HTTP client with access token."""
    access_token = create_access_token(
        user_id=str(test_user.id),
        email=test_user.email,
        roles=[test_user.role.value],
        org_id=str(test_organization.id),
        permissions=test_user.permissions or [],
    )
    async_client.headers["Authorization"] = f"Bearer {access_token}"
    return async_client


# =============================================================================
# Faker & Test Data Fixtures
# =============================================================================

@pytest.fixture(scope="session")
def faker() -> Faker:
    """Create a Faker instance for test data generation."""
    return Faker()


@pytest.fixture
def unique_email(faker: Faker) -> str:
    """Generate a unique email for each test."""
    return f"test_{uuid.uuid4().hex[:8]}@{faker.domain_name()}"


@pytest.fixture
def unique_slug(faker: Faker) -> str:
    """Generate a unique slug."""
    return f"{faker.slug()}-{uuid.uuid4().hex[:6]}"


# =============================================================================
# User & Organization Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_organization(db_session: AsyncSession, unique_slug: str) -> Organization:
    """Create a test organization."""
    org = Organization(
        name="Test Organization",
        slug=unique_slug,
        description="Test organization for testing",
        is_active=True,
    )
    db_session.add(org)
    await db_session.flush()
    return org


@pytest_asyncio.fixture
async def test_user(
    db_session: AsyncSession,
    test_organization: Organization,
    unique_email: str,
    faker: Faker,
) -> User:
    """Create a test user with organization membership."""
    hashed_password = hash_password("TestPassword123!")

    user = User(
        email=unique_email,
        hashed_password=hashed_password,
        full_name=faker.name(),
        role=UserRole.ANALYST,
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.flush()

    # Create membership
    membership = OrganizationMember(
        user_id=user.id,
        organization_id=test_organization.id,
        role=UserRole.ANALYST,
    )
    db_session.add(membership)
    await db_session.commit()
    await db_session.refresh(user)

    return user


@pytest_asyncio.fixture
async def test_admin_user(
    db_session: AsyncSession,
    test_organization: Organization,
    unique_email: str,
    faker: Faker,
) -> User:
    """Create a test admin user."""
    hashed_password = hash_password("AdminPassword123!")

    user = User(
        email=unique_email,
        hashed_password=hashed_password,
        full_name=faker.name(),
        role=UserRole.ORG_ADMIN,
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.flush()

    membership = OrganizationMember(
        user_id=user.id,
        organization_id=test_organization.id,
        role=UserRole.ORG_ADMIN,
    )
    db_session.add(membership)
    await db_session.commit()
    await db_session.refresh(user)

    return user


@pytest_asyncio.fixture
async def test_super_admin(
    db_session: AsyncSession,
    unique_email: str,
    faker: Faker,
) -> User:
    """Create a super admin user (no organization required)."""
    hashed_password = hash_password("SuperAdmin123!")

    user = User(
        email=unique_email,
        hashed_password=hashed_password,
        full_name=faker.name(),
        role=UserRole.SUPER_ADMIN,
        permissions=["*"],
        is_active=True,
        is_verified=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    return user


# =============================================================================
# Token Fixtures
# =============================================================================

@pytest.fixture
def access_token(test_user: User, test_organization: Organization) -> str:
    """Create a valid access token for test user."""
    return create_access_token(
        user_id=str(test_user.id),
        email=test_user.email,
        roles=[test_user.role.value],
        org_id=str(test_organization.id),
        permissions=test_user.permissions or [],
    )


@pytest.fixture
def refresh_token(test_user: User, test_organization: Organization) -> str:
    """Create a valid refresh token for test user."""
    return create_refresh_token(
        user_id=str(test_user.id),
        email=test_user.email,
        roles=[test_user.role.value],
        org_id=str(test_organization.id),
    )


@pytest.fixture
def expired_access_token(test_user: User, test_organization: Organization) -> str:
    """Create an expired access token."""
    from datetime import datetime, timedelta, timezone
    from jose import jwt
    from app.core.config import settings

    payload = {
        "sub": str(test_user.id),
        "email": test_user.email,
        "roles": [test_user.role.value],
        "org_id": str(test_organization.id),
        "permissions": test_user.permissions or [],
        "exp": int((datetime.now(timezone.utc) - timedelta(hours=1)).timestamp()),
        "iat": int((datetime.now(timezone.utc) - timedelta(hours=2)).timestamp()),
        "jti": str(uuid.uuid4()),
        "type": "access",
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


@pytest.fixture
def admin_access_token(test_admin_user: User, test_organization: Organization) -> str:
    """Create an access token for admin user."""
    return create_access_token(
        user_id=str(test_admin_user.id),
        email=test_admin_user.email,
        roles=[test_admin_user.role.value],
        org_id=str(test_organization.id),
        permissions=test_admin_user.permissions or [],
    )


@pytest.fixture
def super_admin_token(test_super_admin: User) -> str:
    """Create an access token for super admin."""
    return create_access_token(
        user_id=str(test_super_admin.id),
        email=test_super_admin.email,
        roles=[test_super_admin.role.value],
        org_id=None,
        permissions=["*"],
    )


# =============================================================================
# Agent Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_department(
    db_session: AsyncSession,
    test_organization: Organization,
) -> Department:
    """Create a test department."""
    dept = Department(
        organization_id=test_organization.id,
        name=DepartmentName.SECURITY,
        display_name="Security Department",
        description="Security and detection agents",
        building_name="Security Tower",
        building_position={"x": 100, "y": 100, "z": 0},
        color="#ef4444",
        icon="shield",
        max_agents=10,
        required_skills=[],
        is_active=True,
    )
    db_session.add(dept)
    await db_session.commit()
    await db_session.refresh(dept)
    return dept


@pytest_asyncio.fixture
async def test_agent(
    db_session: AsyncSession,
    test_organization: Organization,
    test_department: Department,
    faker: Faker,
) -> Agent:
    """Create a test agent."""
    agent = Agent(
        organization_id=test_organization.id,
        department_id=test_department.id,
        name=faker.job(),
        role="Detection Specialist",
        description=faker.text(max_nb_chars=200),
        emoji="🤖",
        color="#8b5cf6",
        position={"x": 50, "y": 50, "z": 0},
        model="claude-sonnet-5-5",
        temperature=0.7,
        max_tokens=8192,
        timeout_seconds=300,
        system_prompt="You are a detection specialist agent.",
        permissions=["detection:read", "detection:write"],
        skill_ids=[],
        status=AgentStatus.IDLE,
        is_active=True,
    )
    db_session.add(agent)
    await db_session.commit()
    await db_session.refresh(agent)
    return agent


@pytest_asyncio.fixture
async def test_agents(
    db_session: AsyncSession,
    test_organization: Organization,
    test_department: Department,
    faker: Faker,
) -> list[Agent]:
    """Create multiple test agents."""
    agents = []
    for i in range(5):
        agent = Agent(
            organization_id=test_organization.id,
            department_id=test_department.id,
            name=f"{faker.job()} {i}",
            role="Analyst",
            description=faker.text(max_nb_chars=200),
            emoji="🤖",
            color="#8b5cf6",
            position={"x": 50 + i * 10, "y": 50, "z": 0},
            model="claude-sonnet-5-5",
            temperature=0.7,
            max_tokens=8192,
            timeout_seconds=300,
            system_prompt="You are an analyst agent.",
            permissions=["analysis:read"],
            skill_ids=[],
            status=AgentStatus.IDLE,
            is_active=True,
        )
        db_session.add(agent)
        agents.append(agent)

    await db_session.commit()
    for agent in agents:
        await db_session.refresh(agent)
    return agents


# =============================================================================
# Boardroom Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_advisor(
    db_session: AsyncSession,
    test_organization: Organization,
    faker: Faker,
) -> Advisor:
    """Create a test advisor."""
    advisor = Advisor(
        organization_id=test_organization.id,
        name=faker.name(),
        role=AdvisorRole.CTO,
        title="Chief Technology Officer",
        system_prompt="You are a CTO advisor.",
        personality_traits=["analytical", "strategic"],
        expertise_areas=["architecture", "scalability"],
        communication_style="professional",
        model="claude-sonnet-5-5",
        temperature=0.7,
        max_tokens=4096,
        vote_weight=1.0,
        veto_power=False,
        avatar_config={},
        is_active=True,
        is_default=False,
    )
    db_session.add(advisor)
    await db_session.commit()
    await db_session.refresh(advisor)
    return advisor


@pytest_asyncio.fixture
async def test_advisors(
    db_session: AsyncSession,
    test_organization: Organization,
    faker: Faker,
) -> list[Advisor]:
    """Create multiple test advisors."""
    advisors = []
    for role in [AdvisorRole.CEO, AdvisorRole.CTO, AdvisorRole.CFO, AdvisorRole.CISO]:
        advisor = Advisor(
            organization_id=test_organization.id,
            name=faker.name(),
            role=role,
            title=role.value.upper(),
            system_prompt=f"You are a {role.value.upper()} advisor.",
            personality_traits=["analytical"],
            expertise_areas=["strategy"],
            communication_style="professional",
            model="claude-sonnet-5-5",
            temperature=0.7,
            max_tokens=4096,
            vote_weight=1.0,
            veto_power=(role == AdvisorRole.CEO),
            avatar_config={},
            is_active=True,
            is_default=False,
        )
        db_session.add(advisor)
        advisors.append(advisor)

    await db_session.commit()
    for advisor in advisors:
        await db_session.refresh(advisor)
    return advisors


@pytest_asyncio.fixture
async def test_boardroom_session(
    db_session: AsyncSession,
    test_organization: Organization,
    test_user: User,
    test_advisors: list[Advisor],
) -> BoardroomSession:
    """Create a test boardroom session."""
    session = BoardroomSession(
        organization_id=test_organization.id,
        created_by=test_user.id,
        title="Test Session",
        description="Test boardroom session",
        topic="Should we invest in new detection models?",
        advisors=[{"advisor_id": str(a.id), "role": a.role.value} for a in test_advisors],
        require_unanimous=False,
        quorum=3,
        cross_examination_enabled=True,
        cross_examination_rounds=2,
        status=SessionStatus.SCHEDULED,
    )
    db_session.add(session)
    await db_session.commit()
    await db_session.refresh(session)
    return session


# =============================================================================
# API Key Fixtures
# =============================================================================

@pytest_asyncio.fixture
async def test_api_key(
    db_session: AsyncSession,
    test_user: User,
    test_organization: Organization,
) -> tuple[str, APIKey]:
    """Create a test API key and return (plain_key, api_key_obj)."""
    from app.core.security import generate_api_key

    plain_key, hashed_key = generate_api_key("tg_test")

    api_key = APIKey(
        user_id=test_user.id,
        organization_id=test_organization.id,
        name="Test API Key",
        key_prefix="tg_test_",
        key_hash=hashed_key,
        permissions=["investigations:read"],
        rate_limit=1000,
        expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )
    db_session.add(api_key)
    await db_session.commit()
    await db_session.refresh(api_key)

    return plain_key, api_key


# =============================================================================
# Mock Fixtures
# =============================================================================

@pytest.fixture
def mock_c2pa() -> Generator[MagicMock, None, None]:
    """Mock c2pa-python library."""
    with patch("app.agents.specialists.HAS_C2PA", True):
        with patch("app.agents.specialists.c2pa") as mock_c2pa_module:
            mock_reader = MagicMock()
            mock_reader.manifest = MagicMock()
            mock_reader.manifest.to_json.return_value = '{"claims": [], "manifest_version": "1.2"}'
            mock_reader.verify.return_value = MagicMock(success=True)
            mock_reader.manifest_store = {}

            mock_c2pa_module.Reader.from_stream.return_value = mock_reader
            yield mock_c2pa_module


@pytest.fixture
def mock_external_api() -> Generator[AsyncMock, None, None]:
    """Mock external API calls."""
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_response = AsyncMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"status": "success", "data": {}}
        mock_post.return_value = mock_response
        yield mock_post


# =============================================================================
# Test Utilities
# =============================================================================

@pytest.fixture
def assert_token_valid():
    """Fixture providing a function to assert token validity."""
    def _assert_token_valid(token: str, expected_user_id: str | None = None) -> TokenData:
        token_data = decode_token(token)
        assert token_data is not None
        assert token_data.type == "access"
        if expected_user_id:
            assert token_data.sub == expected_user_id
        return token_data
    return _assert_token_valid


@pytest.fixture
def assert_response_ok():
    """Fixture providing a function to assert successful response."""
    def _assert_response_ok(response, expected_status: int = 200):
        assert response.status_code == expected_status, f"Expected {expected_status}, got {response.status_code}: {response.text}"
        return response.json()
    return _assert_response_ok


# =============================================================================
# Event Loop
# =============================================================================

@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# =============================================================================
# Pytest Collection Configuration
# =============================================================================

def pytest_configure(config):
    """Configure pytest markers."""
    config.addinivalue_line("markers", "unit: Unit tests")
    config.addinivalue_line("markers", "integration: Integration tests")
    config.addinivalue_line("markers", "slow: Slow tests")
    config.addinivalue_line("markers", "auth: Authentication tests")
    config.addinivalue_line("markers", "agents: Agent tests")
    config.addinivalue_line("markers", "boardroom: Boardroom tests")
    config.addinivalue_line("markers", "websocket: WebSocket tests")
    config.addinivalue_line("markers", "security: Security tests")


# =============================================================================
# Cleanup Fixtures
# =============================================================================

@pytest_asyncio.fixture(autouse=True)
async def cleanup_db_after_test(db_session: AsyncSession):
    """Clean up database after each test."""
    yield
    # The transaction rollback in db_session fixture handles cleanup
    pass