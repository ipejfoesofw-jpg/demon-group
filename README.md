# TrustGuard AI

AI-powered synthetic media detection platform with real-time agent orchestration.

## Overview

TrustGuard AI is a comprehensive platform for detecting synthetic media (deepfakes, AI-generated content) through a multi-agent forensic pipeline. The system uses an ensemble of specialized AI agents that collaborate via a message bus to analyze media, verify authenticity, and produce cryptographic attestations.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      TrustGuard AI Platform                     │
├─────────────────────────────────────────────────────────────────┤
│  Frontend (Next.js 14 + React 18 + TypeScript + Tailwind)      │
│  http://localhost:3000                                          │
├─────────────────────────────────────────────────────────────────┤
│  Backend (FastAPI + Python 3.13 + SQLAlchemy 2.0)              │
│  http://localhost:8000                                          │
│  API Docs: http://localhost:8000/docs                           │
├─────────────────────────────────────────────────────────────────┤
│  Message Bus (Redis Streams)                                    │
│  Agent Registry + WebSocket Server                              │
├─────────────────────────────────────────────────────────────────┤
│  PostgreSQL (Primary DB) + Redis (Message Bus + Cache)         │
└─────────────────────────────────────────────────────────────────┘
```

## Agent Workforce

| Agent | Role | Department | Capabilities |
|-------|------|------------|--------------|
| **Chief Orchestrator** | Pipeline Coordinator | Orchestration | Job management, load balancing, error recovery |
| **C2PA Verifier** | Manifest Parser | Detection | C2PA parsing, manifest validation, signer verification |
| **Ensemble Detector** | N/M Voting | Detection | Mesonet, EfficientNet, Xception, ResNet50, ViT, ensemble voting |
| **Evidence Chain** | Merkle Logger | Forensics | Merkle tree, evidence logging, hash chaining, audit trail |
| **Attestor** | JWT Signer | Forensics | JWT signing, attestation generation, key management |
| **Red Team** | Adversarial Test | Security | JPEG compression, noise, resize, WebP roundtrip, benchmark runner |
| **Investigator** | Case Manager | Investigations | Evidence collection, chain of custody, timeline analysis |
| **Marketing Agent** | Content Creator | Marketing | Campaign planning, content generation, video production |
| **Boardroom** | Strategic Advisor | Governance | Advisory sessions, cross-examination, consensus building |

## Quick Start

### Prerequisites

- **Docker** (for PostgreSQL and Redis)
- **Node.js 20+** and **npm**
- **Python 3.13+** with **uv** (recommended) or pip
- **Make** (optional, for convenience commands)

### Using the Startup Script (Recommended)

```bash
# Make executable and run
chmod +x start-dev.sh
./start-dev.sh
```

This script will:
1. Check dependencies (Python, Node.js, Docker services)
2. Start PostgreSQL and Redis via Docker Compose
3. Create/activate Python virtual environment
4. Install backend dependencies
5. Run database migrations
6. Start backend on port 8000
7. Install frontend dependencies
8. Start frontend on port 3000

### Manual Start

#### 1. Start Infrastructure

```bash
docker compose up -d postgres redis
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
uv venv .venv
source .venv/bin/activate

# Install dependencies
uv pip install -e .

# Run migrations
alembic upgrade head

# Start backend
uv run uvicorn app.main:app --reload --port 8000 --host 0.0.0.0
```

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start frontend
npm run dev -- --port 3000
```

## API Endpoints

### Runtime Agents

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/runtime/agents` | List all runtime agents with live status |
| GET | `/api/v1/runtime/agents/{agent_id}` | Get specific agent status |
| POST | `/api/v1/runtime/agents/{agent_id}/command` | Send command to agent |

### Pipeline

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/runtime/pipeline/stats` | Get pipeline statistics |
| GET | `/api/v1/runtime/pipeline/jobs` | List jobs (query: status, limit) |
| GET | `/api/v1/runtime/pipeline/jobs/{job_id}` | Get job status |
| POST | `/api/v1/runtime/pipeline/jobs` | Submit new detection job |
| POST | `/api/v1/runtime/pipeline/jobs/{job_id}/cancel` | Cancel job |
| POST | `/api/v1/runtime/pipeline/jobs/{job_id}/retry` | Retry failed job |

### Red Team

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/runtime/redteam/run` | Trigger red team benchmark |
| GET | `/api/v1/runtime/redteam/results` | Get benchmark results |

### Message Bus

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/runtime/message-bus/history` | Get message history |
| GET | `/api/v1/runtime/message-bus/stream-info` | Get Redis Stream info |

### WebSocket

| Endpoint | Description |
|----------|-------------|
| `ws://localhost:8000/ws` | Real-time agent updates |

## Authentication

The API uses JWT Bearer tokens. Include in requests:

```
Authorization: Bearer <token>
```

### Test User

For development, a test user is pre-configured:

- **Email**: test@trustguard.ai
- **Role**: SUPER_ADMIN
- **Permissions**: agents:read, agents:write

Generate a token:

```bash
cd backend
.venv/bin/python -c "
import jwt
from datetime import datetime, timedelta, timezone
from uuid import uuid4

payload = {
    'sub': '5a0e5f76-e433-42e3-920f-52d5ed192c64',
    'email': 'test@trustguard.ai',
    'roles': ['SUPER_ADMIN'],
    'org_id': '1c7d6c41-e956-48e4-bbf9-3a5e539f2bf3',
    'permissions': ['agents:read', 'agents:write'],
    'exp': int((datetime.now(timezone.utc) + timedelta(hours=24)).timestamp()),
    'iat': int(datetime.now(timezone.utc).timestamp()),
    'jti': str(uuid4()),
    'type': 'access'
}
token = jwt.encode(payload, 'dev-secret-key-change-in-production-min-32-chars', algorithm='HS256')
print(token)
"
```

## Frontend Pages

| Route | Description |
|-------|-------------|
| `/` | Town - Executive dashboard with live metrics |
| `/dashboard` | Dashboard - Overview with pipeline stats |
| `/agents` | Agents - Live agent graph with real-time status |
| `/pipeline` | Pipeline - Job queue and processing visualization |
| `/investigations` | Investigations - Case management |
| `/redteam` | Red Team - Adversarial testing results |
| `/settings` | Settings - Configuration |

## Development

### Project Structure

```
trustguard-ai/
├── backend/
│   ├── app/
│   │   ├── agents/           # Agent implementations
│   │   ├── api/v1/           # API routes
│   │   ├── core/             # Config, security, database
│   │   ├── models/           # SQLAlchemy models
│   │   ├── websocket/        # WebSocket handlers
│   │   └── main.py           # FastAPI app
│   ├── alembic/              # Database migrations
│   ├── pyproject.toml        # Python dependencies
│   └── .venv/                # Virtual environment
├── frontend/
│   ├── src/
│   │   ├── app/              # Next.js App Router pages
│   │   ├── components/       # React components
│   │   ├── lib/              # API client, utilities
│   │   ├── types/            # TypeScript types
│   │   └── hooks/            # Custom React hooks
│   ├── package.json
│   └── tailwind.config.ts
├── docker-compose.yml
└── start-dev.sh
```

### Running Tests

```bash
# Backend tests
cd backend
uv run pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend
cd backend
uv run ruff check .
uv run mypy .

# Frontend
cd frontend
npm run lint
npm run type-check
```

## Environment Variables

### Backend (`.env` or `backend/.env`)

```env
# Database
DATABASE_URL=postgresql+asyncpg://trustguard:trustguard@localhost:5432/trustguard

# Redis
REDIS_URL=redis://localhost:6379/0

# Security
SECRET_KEY=dev-secret-key-change-in-production-min-32-chars
ENVIRONMENT=development
DEBUG=true

# CORS
CORS_ORIGINS=["http://localhost:3000"]
```

### Frontend (`.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

## Troubleshooting

### Backend won't start

1. Check PostgreSQL and Redis are running:
   ```bash
   docker compose ps
   ```

2. Check virtual environment:
   ```bash
   cd backend && source .venv/bin/activate && python -c "import app"
   ```

3. Check port 8000 is free:
   ```bash
   lsof -i :8000
   ```

### Frontend won't start

1. Check Node.js version:
   ```bash
   node --version  # Should be 20+
   ```

2. Clear node_modules and reinstall:
   ```bash
   cd frontend && rm -rf node_modules package-lock.json && npm install
   ```

3. Check port 3000 is free:
   ```bash
   lsof -i :3000
   ```

### Database Issues

1. Reset database:
   ```bash
   docker compose down -v postgres
   docker compose up -d postgres
   cd backend && alembic upgrade head
   ```

2. Check migrations:
   ```bash
   cd backend && alembic current
   ```

### WebSocket Connection Fails

- Ensure backend is running on port 8000
- Check browser console for CORS errors
- Verify `NEXT_PUBLIC_WS_URL` in frontend env

## Production Deployment

### Docker

```bash
# Build images
docker compose -f docker-compose.yml -f docker-compose.prod.yml build

# Deploy
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Environment Considerations

- Use **RS256** for JWT in production (configure Vault/key management)
- Set `ENVIRONMENT=production` and `DEBUG=false`
- Use proper `SECRET_KEY` (32+ chars)
- Configure PostgreSQL connection pooling
- Enable Redis persistence
- Set up proper CORS origins
- Configure TLS/SSL termination

## License

Proprietary - TrustGuard AI

## Support

For issues and feature requests, please use the internal issue tracker.