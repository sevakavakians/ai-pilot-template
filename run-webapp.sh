#!/bin/bash

# HR Analytics Web Application Launcher

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=====================================${NC}"
echo -e "${GREEN}  HR Analytics Web Application       ${NC}"
echo -e "${BLUE}=====================================${NC}"
echo ""

# Discover suitable Python interpreter (prefer 3.11)
PYTHON_BIN="${PYTHON_BIN:-}"
if [ -z "$PYTHON_BIN" ]; then
    for candidate in python3.11 python3.12 python3.10 python3; do
        if command -v "$candidate" >/dev/null 2>&1; then
            PYTHON_BIN="$candidate"
            break
        fi
    done
fi

if [ -z "$PYTHON_BIN" ]; then
    echo -e "${RED}No Python interpreter found. Install Python 3.11 (e.g. 'brew install python@3.11') and retry.${NC}"
    exit 1
fi

PY_VERSION=$("$PYTHON_BIN" -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${GREEN}Using Python ${PY_VERSION}${NC}"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    "$PYTHON_BIN" -m venv venv
    source venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements-webapp.txt
else
    source venv/bin/activate
    echo -e "${GREEN}Virtual environment activated${NC}"
fi

# Check if web dependencies are installed
echo -e "${YELLOW}Checking web dependencies...${NC}"
python -c "import fastapi, uvicorn" 2>/dev/null || {
    echo -e "${YELLOW}Installing web dependencies...${NC}"
    python -m pip install -r requirements-webapp.txt
}
echo -e "${GREEN}Dependencies OK${NC}"

# Start the web application
echo ""
echo -e "${BLUE}Starting HR Analytics Web Application...${NC}"
echo -e "${YELLOW}Backend API: http://localhost:8000${NC}"
echo -e "${YELLOW}Dashboard: http://localhost:8000/static/index.html${NC}"
echo ""
echo -e "${GREEN}Press Ctrl+C to stop the server${NC}"
echo ""

# Setup static files (only if they don't exist or are older)
echo -e "${YELLOW}Setting up static files...${NC}"
mkdir -p webapp/static

# Check if FORCE_COPY_STATIC environment variable is set
if [ "${FORCE_COPY_STATIC}" = "true" ]; then
    echo -e "${YELLOW}Force copying frontend files (FORCE_COPY_STATIC=true)...${NC}"
    cp webapp/frontend/public/* webapp/static/ 2>/dev/null || true
elif [ ! -f "webapp/static/index.html" ]; then
    echo -e "${YELLOW}Copying frontend files (first time)...${NC}"
    cp webapp/frontend/public/* webapp/static/ 2>/dev/null || true
elif [ "webapp/frontend/public/index.html" -nt "webapp/static/index.html" ]; then
    echo -e "${YELLOW}Frontend files are newer, copying...${NC}"
    cp webapp/frontend/public/* webapp/static/ 2>/dev/null || true
else
    echo -e "${GREEN}Static files are up to date (keeping current version)${NC}"
fi
echo -e "${GREEN}Static files ready${NC}"

# Start the FastAPI server from project root
echo -e "${BLUE}Starting FastAPI server...${NC}"
cd webapp/backend
PYTHONPATH="../../:$PYTHONPATH" python main.py