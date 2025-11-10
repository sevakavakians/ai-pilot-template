#!/bin/bash

# HR Analysis System Initialization Script
# This script sets up the development environment for the HR analysis project

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=====================================${NC}"
echo -e "${GREEN}  HR Analysis System Initialization  ${NC}"
echo -e "${BLUE}=====================================${NC}"
echo ""

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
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
    echo -e "${RED}❌ No Python interpreter found. Install Python 3.11 (e.g. 'brew install python@3.11') and retry.${NC}"
    exit 1
fi

PY_VERSION=$("$PYTHON_BIN" -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo -e "${GREEN}✓ Found Python ${PY_VERSION}${NC}"

# Create virtual environment
echo -e "${YELLOW}Setting up virtual environment...${NC}"
if [ -d "venv" ]; then
    echo -e "${YELLOW}  Virtual environment already exists. Removing old one...${NC}"
    rm -rf venv
fi

"$PYTHON_BIN" -m venv venv
source venv/bin/activate
echo -e "${GREEN}✓ Virtual environment created${NC}"

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
python -m pip install --quiet --upgrade pip
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
python -m pip install -r requirements-core.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create necessary directories
echo -e "${YELLOW}Creating project directories...${NC}"
mkdir -p data/raw data/processed reports output notebooks
echo -e "${GREEN}✓ Directories created${NC}"

# Check for data files
echo -e "${YELLOW}Checking for data files...${NC}"
DATA_DIR="src/data"
DOCS_DIR="docs/src"

if [ -f "${DATA_DIR}/herp_candidacies_at-2025-08-19 (1).csv" ] || \
   [ -f "${DATA_DIR}/herp_candidacies_at-2025-08-19 (1).numbers" ] || \
   [ -f "${DOCS_DIR}/herp_candidacies_at-2025-08-19 (1).numbers" ]; then
    echo -e "${GREEN}✓ Candidacy data file found${NC}"
else
    echo -e "${YELLOW}⚠️  Candidacy data file not found. Please place your data files in ${DATA_DIR}/ or ${DOCS_DIR}/${NC}"
fi

if [ -f "${DATA_DIR}/herp_evaluation_results_at-2025-08-19 (2).csv" ] || \
   [ -f "${DATA_DIR}/herp_evaluation_results_at-2025-08-19 (2).numbers" ] || \
   [ -f "${DOCS_DIR}/herp_evaluation_results_at-2025-08-19 (2).numbers" ]; then
    echo -e "${GREEN}✓ Evaluation data file found${NC}"
else
    echo -e "${YELLOW}⚠️  Evaluation data file not found. Please place your data files in ${DATA_DIR}/ or ${DOCS_DIR}/${NC}"
fi

# Run tests
echo -e "${YELLOW}Running tests...${NC}"
python -m pytest tests/ -v --tb=short || echo -e "${YELLOW}⚠️  Some tests failed. This is expected if data files are missing.${NC}"

echo ""
echo -e "${BLUE}=====================================${NC}"
echo -e "${GREEN}✓ Initialization complete!${NC}"
echo -e "${BLUE}=====================================${NC}"
echo ""
echo -e "Next steps:"
echo -e "  1. ${YELLOW}Place your data files in src/data/ directory:${NC}"
echo -e "     - herp_candidacies_at-2025-08-19 (1).csv or .numbers"
echo -e "     - herp_evaluation_results_at-2025-08-19 (2).csv or .numbers"
echo -e ""
echo -e "  2. ${YELLOW}Run analysis commands:${NC}"
echo -e "     ${BLUE}./run.sh summary${NC}              - Get data summary"
echo -e "     ${BLUE}./run.sh analyze-candidacies${NC}  - Analyze candidacy data"
echo -e "     ${BLUE}./run.sh analyze-evaluations${NC}  - Analyze evaluation data"
echo -e ""
echo -e "  3. ${YELLOW}Or use Make commands:${NC}"
echo -e "     ${BLUE}make analyze-all${NC}              - Run all analyses"
echo -e "     ${BLUE}make test${NC}                     - Run tests"
echo -e "     ${BLUE}make notebook${NC}                 - Start Jupyter notebook"
echo ""