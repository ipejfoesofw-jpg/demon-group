#!/bin/bash
# TrustGuard AI Development Startup Script
# Starts both backend and frontend servers with proper cleanup

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project root
PROJECT_ROOT="/home/x/trustguard-ai"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

# PIDs for cleanup
BACKEND_PID=""
FRONTEND_PID=""

# Cleanup function
cleanup() {
    echo -e "\n${YELLOW}Shutting down servers...${NC}"

    if [ -n "$BACKEND_PID" ]; then
        echo -e "${BLUE}Stopping backend (PID: $BACKEND_PID)...${NC}"
        kill -TERM "$BACKEND_PID" 2>/dev/null || true
        wait "$BACKEND_PID" 2>/dev/null || true
    fi

    if [ -n "$FRONTEND_PID" ]; then
        echo -e "${BLUE}Stopping frontend (PID: $FRONTEND_PID)...${NC}"
        kill -TERM "$FRONTEND_PID" 2>/dev/null || true
        wait "$FRONTEND_PID" 2>/dev/null || true
    fi

    # Kill any remaining processes on our ports
    lsof -ti:8000 | xargs kill -9 2>/dev/null || true
    lsof -ti:3000 | xargs kill -9 2>/dev/null || true

    echo -e "${GREEN}All servers stopped.${NC}"
    exit 0
}

# Trap signals for cleanup
trap cleanup SIGINT SIGTERM EXIT

# Check dependencies
check_dependencies() {
    echo -e "${BLUE}Checking dependencies...${NC}"

    # Check for Python/uvicorn
    if ! command -v uv &> /dev/null && ! command -v uvicorn &> /dev/null; then
        echo -e "${RED}Error: uv or uvicorn not found. Install with: pip install uvicorn${NC}"
        exit 1
    fi

    # Check for npm
    if ! command -v npm &> /dev/null; then
        echo -e "${RED}Error: npm not found. Install Node.js${NC}"
        exit 1
    fi

    # Check for Redis (optional but recommended)
    if ! command -v redis-cli &> /dev/null; then
        echo -e "${YELLOW}Warning: Redis not found. Backend may not work properly.${NC}"
        echo -e "${YELLOW}Install with: sudo apt-get install redis-server${NC}"
    fi

    # Check for PostgreSQL (optional but recommended)
    if ! command -v psql &> /dev/null; then
        echo -e "${YELLOW}Warning: PostgreSQL not found. Backend may not work properly.${NC}"
        echo -e "${YELLOW}Install with: sudo apt-get install postgresql${NC}"
    fi

    echo -e "${GREEN}Dependencies checked.${NC}"
}

# Start backend
start_backend() {
    echo -e "${BLUE}Starting backend on port 8000...${NC}"
    cd "$BACKEND_DIR"

    # Check if virtual environment exists, if not create it
    if [ ! -d ".venv" ]; then
        echo -e "${YELLOW}Creating virtual environment...${NC}"
        uv venv .venv 2>/dev/null || python3 -m venv .venv
    fi

    # Activate virtual environment and install dependencies
    source .venv/bin/activate

    # Install dependencies if needed
    if [ ! -f ".venv/installed" ] || [ "pyproject.toml" -nt ".venv/installed" ]; then
        echo -e "${YELLOW}Installing backend dependencies...${NC}"
        uv pip install -e . 2>/dev/null || pip install -e .
        touch .venv/installed
    fi

    # Run database migrations if needed
    if command -v alembic &> /dev/null; then
        echo -e "${YELLOW}Running database migrations...${NC}"
        alembic upgrade head 2>/dev/null || echo -e "${YELLOW}Warning: Could not run migrations (database may not be running)${NC}"
    fi

    # Start uvicorn in background
    if command -v uv &> /dev/null; then
        uv run uvicorn app.main:app --reload --port 8000 --host 0.0.0.0 &
    else
        uvicorn app.main:app --reload --port 8000 --host 0.0.0.0 &
    fi

    BACKEND_PID=$!
    echo -e "${GREEN}Backend started (PID: $BACKEND_PID)${NC}"

    # Wait for backend to be ready
    echo -e "${BLUE}Waiting for backend to be ready...${NC}"
    for i in {1..30}; do
        if curl -s http://localhost:8000/health > /dev/null 2>&1; then
            echo -e "${GREEN}Backend is ready!${NC}"
            return 0
        fi
        sleep 1
    done

    echo -e "${RED}Backend failed to start within 30 seconds${NC}"
    return 1
}

# Start frontend
start_frontend() {
    echo -e "${BLUE}Starting frontend on port 3000...${NC}"
    cd "$FRONTEND_DIR"

    # Install dependencies if needed
    if [ ! -d "node_modules" ] || [ "package.json" -nt "node_modules/.installed" ]; then
        echo -e "${YELLOW}Installing frontend dependencies...${NC}"
        npm install
        touch node_modules/.installed
    fi

    # Start Next.js dev server in background
    npm run dev -- --port 3000 &

    FRONTEND_PID=$!
    echo -e "${GREEN}Frontend started (PID: $FRONTEND_PID)${NC}"

    # Wait for frontend to be ready
    echo -e "${BLUE}Waiting for frontend to be ready...${NC}"
    for i in {1..60}; do
        if curl -s http://localhost:3000 > /dev/null 2>&1; then
            echo -e "${GREEN}Frontend is ready!${NC}"
            return 0
        fi
        sleep 1
    done

    echo -e "${RED}Frontend failed to start within 60 seconds${NC}"
    return 1
}

# Main
main() {
    echo -e "${GREEN}"
    echo "╔═══════════════════════════════════════════════════════════╗"
    echo "║         TrustGuard AI Development Environment             ║"
    echo "║                    Starting servers...                    ║"
    echo "╚═══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"

    check_dependencies
    start_backend
    start_frontend

    echo -e "\n${GREEN}╔═══════════════════════════════════════════════════════════╗"
    echo -e "║  All servers running!                                     ║"
    echo -e "║  Backend:  http://localhost:8000                          ║"
    echo -e "║  Frontend: http://localhost:3000                          ║"
    echo -e "║  API Docs: http://localhost:8000/docs                     ║"
    echo -e "╚═══════════════════════════════════════════════════════════╝${NC}"
    echo -e "\n${YELLOW}Press Ctrl+C to stop all servers${NC}\n"

    # Keep script running and wait for processes
    wait $BACKEND_PID $FRONTEND_PID
}

main