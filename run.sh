#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$ROOT/backend/.venv"

GREEN='\033[0;32m'
CYAN='\033[0;36m'
RED='\033[0;31m'
NC='\033[0m'

# --- Activate venv ---
if [ -d "$VENV_DIR" ]; then
    source "$VENV_DIR/bin/activate"
else
    echo -e "${RED}Virtual environment not found. Run ./setup.sh first.${NC}"
    exit 1
fi

# --- Kill anything already on our ports ---
echo -e "${CYAN}Cleaning up stale processes...${NC}"
lsof -ti :8000 2>/dev/null | xargs kill 2>/dev/null || true
lsof -ti :3000 2>/dev/null | xargs kill 2>/dev/null || true
rm -f "$ROOT/frontend/.next/dev/lock"
sleep 1

cleanup() {
    echo ""
    echo -e "${CYAN}Shutting down...${NC}"
    kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
    wait "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
    echo "Done."
}
trap cleanup EXIT INT TERM

# --- Backend ---
echo -e "${GREEN}Starting backend (http://localhost:8000)...${NC}"
cd "$ROOT/backend"
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!

# --- Frontend ---
echo -e "${GREEN}Starting frontend (http://localhost:3000)...${NC}"
cd "$ROOT/frontend"
npm run dev -- --port 3000 &
FRONTEND_PID=$!

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Amendment Impact Analyzer is running${NC}"
echo -e "${GREEN}  Frontend:  http://localhost:3000${NC}"
echo -e "${GREEN}  Backend:   http://localhost:8000${NC}"
echo -e "${GREEN}  Press Ctrl+C to stop both${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

wait
