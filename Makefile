# Makefile for HR-analysis project

# Use virtual environment if it exists
VENV_BIN := $(if $(wildcard venv/bin/activate), venv/bin/, )
PYTHON := $(VENV_BIN)python

.PHONY: help install dev test lint format clean build run

# Default target
help:
	@echo "Available commands:"
	@echo "  make install    - Install production dependencies"
	@echo "  make dev        - Install development dependencies and setup"
	@echo "  make test       - Run tests"
	@echo "  make lint       - Run code linting"
	@echo "  make format     - Format code with black"
	@echo "  make clean      - Remove generated files"
	@echo "  make build      - Build the project"
	@echo "  make run        - Run the main application"
	@echo "  make webapp     - Start web application"

# Installation
install:
	$(PYTHON) -m pip install -r requirements-core.txt

dev: install
	$(PYTHON) -m pip install -e .
	pre-commit install 2>/dev/null || true

# Testing
test:
	$(PYTHON) -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term

test-unit:
	$(PYTHON) -m pytest tests/unit/ -v

test-integration:
	$(PYTHON) -m pytest tests/integration/ -v

# Code quality
lint:
	$(PYTHON) -m flake8 src/ tests/
	$(PYTHON) -m mypy src/

format:
	$(PYTHON) -m black src/ tests/

check: lint
	$(PYTHON) -m black --check src/ tests/

# Cleaning
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info/ .coverage htmlcov/ .pytest_cache/

# Building
build: clean
	@echo "Building HR-analysis project..."
	$(PYTHON) -m py_compile src/**/*.py 2>/dev/null || true
	@echo "Build complete!"

# Running
run:
	$(PYTHON) -m src.main

# Data processing
process-data:
	$(PYTHON) -m src.data.processor

# Analysis
analyze-candidacies:
	$(PYTHON) -m src.main analyze-candidacies

analyze-evaluations:
	$(PYTHON) -m src.main analyze-evaluations

analyze-all: analyze-candidacies analyze-evaluations
	@echo "All analyses complete!"

# Reports
generate-report:
	$(PYTHON) -m src.reports.generator

# Jupyter
notebook:
	$(VENV_BIN)jupyter notebook notebooks/

# Web Application
webapp:
	./run-webapp.sh

install-webapp:
	$(PYTHON) -m pip install -r requirements-webapp.txt