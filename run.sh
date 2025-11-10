#!/bin/bash

# HR Analysis System Runner Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}HR Analysis System${NC}"
echo "===================="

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
PY_MAJOR=$("$PYTHON_BIN" -c 'import sys; print(sys.version_info[0])')
PY_MINOR=$("$PYTHON_BIN" -c 'import sys; print(sys.version_info[1])')

if [ "$PY_MAJOR" -ne 3 ] || [ "$PY_MINOR" -lt 10 ] || [ "$PY_MINOR" -gt 12 ]; then
    echo -e "${RED}Detected Python ${PY_VERSION}. This project currently supports Python 3.10–3.12 (pandas/build tooling fails on 3.13+).${NC}"
    echo -e "${YELLOW}Install Python 3.11 and rerun with 'PYTHON_BIN=python3.11 ./run.sh <command>'.${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    "$PYTHON_BIN" -m venv venv
    source venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements-core.txt
else
    source venv/bin/activate
fi

# Run the main application with arguments
if [ $# -eq 0 ]; then
    echo -e "${YELLOW}Usage: ./run.sh [command] [options]${NC}"
    echo ""
    echo "Available commands:"
    echo "  summary              - Get data summary"
    echo "  analyze-candidacies  - Analyze candidacy data"
    echo "  analyze-evaluations  - Analyze evaluation data"
    echo ""
    python -m src.main --help
else
    python -m src.main "$@"
fi
