#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$ROOT/backend/.venv"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# --- Version checks ---
if ! command -v python3 &>/dev/null; then
    echo -e "${RED}Error: python3 is not installed. Python 3.11+ is required.${NC}" && exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
if [ "$PYTHON_MAJOR" -lt 3 ] || { [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 11 ]; }; then
    echo -e "${RED}Error: Python 3.11+ is required (found $PYTHON_VERSION).${NC}" && exit 1
fi

if ! command -v node &>/dev/null; then
    echo -e "${RED}Error: Node.js is not installed. Node 18+ is required.${NC}" && exit 1
fi

NODE_MAJOR=$(node -v | cut -d. -f1 | tr -d 'v')
if [ "$NODE_MAJOR" -lt 18 ]; then
    echo -e "${RED}Error: Node.js 18+ is required (found $(node -v)).${NC}" && exit 1
fi

# --- Python virtual environment ---
echo -e "${GREEN}[1/3] Setting up Python virtual environment & installing backend dependencies...${NC}"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
    echo "  Created venv at backend/.venv"
fi
source "$VENV_DIR/bin/activate"
pip install -q -r "$ROOT/backend/requirements.txt"
echo "  Backend dependencies installed."

# --- Frontend ---
echo ""
echo -e "${GREEN}[2/3] Installing frontend dependencies...${NC}"
cd "$ROOT/frontend"
npm install

# --- Sample data ---
echo ""
echo -e "${GREEN}[3/3] Sample SEC EDGAR documents...${NC}"
if ls "$ROOT/sample_docs/"*.html 1>/dev/null 2>&1; then
    echo "  Already downloaded — skipping. (Delete sample_docs/*.html to re-download.)"
else
    cd "$ROOT"
    python3 scripts/download_samples.py
fi

echo ""
echo -e "${GREEN}Setup complete! Run the app with:${NC}"
echo "  ./run.sh"
