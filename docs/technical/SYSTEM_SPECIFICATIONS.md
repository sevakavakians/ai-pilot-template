# SYSTEM SPECIFICATIONS

**Document Version**: 1.0  
**Last Updated**: 2025-11-10  
**Purpose**: Complete technical specifications for HR-analysis system reconstruction

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Specifications](#architecture-specifications)
3. [Technology Stack Requirements](#technology-stack-requirements)
4. [Component Specifications](#component-specifications)
5. [File System Structure](#file-system-structure)
6. [Configuration Requirements](#configuration-requirements)
7. [Build System Specifications](#build-system-specifications)
8. [Runtime Environment](#runtime-environment)
9. [Security Specifications](#security-specifications)
10. [Performance Requirements](#performance-requirements)
11. [Integration Specifications](#integration-specifications)
12. [Development Workflow](#development-workflow)

## System Overview

### Purpose and Scope
The HR-analysis system is a comprehensive analytics platform for processing HERP (HR platform) data including:
- Candidacy application data analysis
- Evaluation results processing  
- Interviewer behavior analysis with Japanese text processing
- Interactive web dashboard with real-time filtering
- CLI interface for batch processing

### System Architecture Pattern
**Architecture**: Multi-layer application with clean separation of concerns
- **Presentation Layer**: JavaScript SPA with static file serving
- **API Layer**: FastAPI with RESTful endpoints and automatic OpenAPI documentation
- **Business Logic Layer**: Python analysis modules with pluggable analyzers
- **Data Layer**: File-based data processing with pandas DataFrame operations
- **Cache Layer**: File-based keyword analysis cache with hash-based invalidation

### Core Design Principles
1. **Modularity**: Loosely coupled components with clear interfaces
2. **Extensibility**: Pluggable analyzer architecture for new analysis types
3. **Performance**: Caching strategy for expensive operations (keyword analysis)
4. **Multilingual Support**: Japanese text processing with morphological analysis
5. **File Format Flexibility**: Support for CSV, Excel (.xlsx/.xls), and Apple Numbers formats
6. **Real-time Filtering**: Dynamic data filtering without full page reloads

## Architecture Specifications

### System Architecture Diagram
```
┌─────────────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                                  │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │   Web Browser   │    │  CLI Interface  │                    │
│  │  (JavaScript)   │    │    (Python)     │                    │
│  └─────────────────┘    └─────────────────┘                    │
└─────────────────┬───────────────────┬─────────────────────────┘
                  │                   │
                  │ HTTP/JSON         │ Direct Calls
                  │                   │
┌─────────────────▼───────────────────▼─────────────────────────┐
│                   API LAYER                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │               FastAPI Application                        │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐   │   │
│  │  │   Routes    │  │ Middleware  │  │  Static Files   │   │   │
│  │  │ /api/...    │  │ CORS, Auth  │  │   Serving       │   │   │
│  │  └─────────────┘  └─────────────┘  └─────────────────┘   │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          │ Python Imports
                          │
┌─────────────────────────▼─────────────────────────────────────┐
│                 BUSINESS LOGIC LAYER                           │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │ Candidacy       │  │ Evaluation      │  │  Keyword      │  │
│  │ Analyzer        │  │ Analyzer        │  │  Analyzer     │  │
│  └─────────────────┘  └─────────────────┘  └───────────────┘  │
│                              │                                 │
│                              ▼                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Data Loader                                 │   │
│  │  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────┐ │   │
│  │  │   CSV   │  │  Excel  │  │ Numbers │  │ Validation  │ │   │
│  │  │ Parser  │  │ Parser  │  │ Parser  │  │  & Cleanup  │ │   │
│  │  └─────────┘  └─────────┘  └─────────┘  └─────────────┘ │   │
│  └─────────────────────────────────────────────────────────┘   │
└─────────────────────────┬─────────────────────────────────────┘
                          │
                          │ File I/O
                          │
┌─────────────────────────▼─────────────────────────────────────┐
│                    DATA LAYER                                  │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐  │
│  │ Source Files    │  │   Cache Store   │  │ Report Output │  │
│  │ CSV/Excel/      │  │   JSON Files    │  │   JSON Files  │  │
│  │ Numbers         │  │   (Keywords)    │  │               │  │
│  └─────────────────┘  └─────────────────┘  └───────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow
```
Data Upload Flow:
File Upload → FastAPI Endpoint → HERPDataLoader → DataFrame → Analyzer → Cache → Response

Analysis Request Flow:
HTTP Request → Route Handler → Cached Check → Analysis Engine → Result Transformation → JSON Response

Real-time Filter Flow:
Filter Selection → API Call with Parameters → Filtered DataFrame → Re-analysis → Chart Update
```

## Technology Stack Requirements

### Core Language Requirements
```yaml
Python:
  version: ">=3.9, <4.0"
  recommended: "3.11"
  rationale: "Modern async support, performance improvements, type hint enhancements"

JavaScript:
  version: "ES6+ (ES2015)"
  features_required:
    - Arrow functions
    - Classes  
    - Modules
    - Async/await
    - Destructuring
```

### Backend Framework Stack
```yaml
FastAPI:
  version: "0.104.1"
  rationale: "High-performance async API framework with automatic OpenAPI docs"
  
Uvicorn:
  purpose: "ASGI server for FastAPI"
  configuration: "Development: reload=True, Production: workers=4"
  
Pydantic:
  purpose: "Data validation and serialization (FastAPI dependency)"
```

### Data Processing Stack
```yaml
pandas:
  version: "2.1.4"
  purpose: "Primary data manipulation and analysis"
  memory_optimization: "Use dtype optimization for large datasets"

numpy:
  version: "1.26.4" 
  purpose: "Numerical computing foundation"

openpyxl:
  purpose: "Excel file reading (.xlsx, .xlsm)"

numbers-parser:
  purpose: "Apple Numbers file support"
  installation: "Optional dependency for Numbers format support"
```

### Analytics and ML Stack
```yaml
scipy:
  version: "1.11.4"
  purpose: "Statistical computations"

scikit-learn:
  version: "1.3.2"
  purpose: "Machine learning for keyword categorization"

statsmodels:
  version: "0.14.1"
  purpose: "Advanced statistical analysis"
```

### Japanese Text Processing
```yaml
Janome:
  version: "0.5.0"
  purpose: "Japanese morphological analysis"
  configuration:
    - Part-of-speech tagging
    - Stop word filtering
    - Tokenization

sentence-transformers:
  version: "2.7.0"
  purpose: "Multilingual semantic analysis"
  models: "Pre-trained Japanese models for text similarity"
```

### Development and Testing Stack
```yaml
pytest:
  version: "7.4.3"
  configuration: "Coverage reporting, fixture management"

pytest-cov:
  version: "4.1.0"
  purpose: "Test coverage reporting"

black:
  version: "23.12.1"
  configuration: "Line length: 100, Python 3.9+ target"

flake8:
  version: "7.0.0"
  purpose: "Code style enforcement"

mypy:
  version: "1.7.1"
  purpose: "Static type checking"
```

### Frontend Technology Stack
```yaml
Vanilla JavaScript:
  rationale: "No framework dependency, faster loading, easier maintenance"
  
Plotly.js:
  version: "Latest CDN"
  purpose: "Interactive chart generation"
  chart_types:
    - Pie charts
    - Line charts
    - Bar charts
    - Horizontal bars
    
Axios:
  version: "Latest CDN"
  purpose: "HTTP client for API communication"
  
CSS3:
  features: "Grid, Flexbox, CSS Variables"
```

## Component Specifications

### 1. Data Loader Component (`src/data/loader.py`)

**Class**: `HERPDataLoader`
**Purpose**: Unified data loading interface with multi-format support

#### Constructor
```python
def __init__(self, data_dir: Optional[Path] = None):
    """
    Args:
        data_dir: Optional data directory path. Defaults to src/data/
    """
```

#### Core Methods Specification
```python
def load_candidacy_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
    """Load HERP candidacy data from file or default location
    
    Default Files Searched (in order):
    - herp_candidacies_at-2025-08-19 (1).csv
    - herp_candidacies_at-2025-08-19 (1).numbers
    
    Search Locations:
    1. self.data_dir (default: src/data/)
    2. self.data_dir.parent
    3. docs/src/
    
    Returns:
        DataFrame with preprocessed candidacy data
        
    Preprocessing Steps:
    1. Convert date columns ('応募時刻', '選考終了日時') to datetime
    2. Convert '年齢' to numeric
    3. Fill categorical NaNs with '不明'
    4. Cast categorical columns to string type
    """

def load_evaluation_data(self, file_path: Optional[str] = None) -> pd.DataFrame:
    """Load HERP evaluation data from file or default location
    
    Default Files Searched:
    - herp_evaluation_results_at-2025-08-19 (2).csv
    - herp_evaluation_results_at-2025-08-19 (2).numbers
    
    Preprocessing Steps:
    1. Convert score columns (containing 'スコア' or '評価') to numeric
    2. Handle missing values with coercion
    """

def get_job_positions(self, file_path: Optional[str] = None) -> List[str]:
    """Extract unique job positions from candidacy data
    
    Returns:
        Sorted list of unique job positions, excluding:
        - Null/empty values
        - Dash entries ('–')
        - Empty strings
    """

def filter_candidacy_by_job_position(
    self, 
    job_positions: Optional[List[str]] = None, 
    file_path: Optional[str] = None
) -> pd.DataFrame:
    """Filter candidacy data by job positions
    
    Args:
        job_positions: List of positions to include. If None or contains "全て", returns all data
        
    Returns:
        Filtered DataFrame
    """
```

#### File Format Support Implementation
```python
def _read_spreadsheet(self, file_path: Path) -> pd.DataFrame:
    """Multi-format file reader
    
    Supported Formats:
    - CSV: Auto-detects title rows, handles Japanese encoding (UTF-8)
    - Excel: .xlsx, .xlsm, .xls via openpyxl engine
    - Numbers: Apple Numbers format via numbers-parser
    
    CSV Title Row Detection:
    - Compares first and second lines for comma presence
    - If first line has no commas but second does, skips first line
    """
```

### 2. Analysis Components

#### Candidacy Analyzer (`src/analysis/candidacy_analyzer.py`)

**Class**: `CandidacyAnalyzer`
**Purpose**: Comprehensive candidacy data analysis

```python
class CandidacyAnalyzer:
    def __init__(self, df: pd.DataFrame):
        """Initialize with candidacy DataFrame"""
        
    def generate_full_report(self) -> Dict[str, Any]:
        """Generate comprehensive candidacy analysis report
        
        Returns:
            {
                'summary': {...},
                'application_channels': {...},
                'scout_effectiveness': {...},
                'timeline': {...},
                'demographics': {...},
                'job_positions': {...}
            }
        """
        
    def analyze_application_channels(self) -> Dict[str, Any]:
        """Analyze application channel distribution and effectiveness
        
        Returns:
            {
                'percentage': {channel: percentage, ...},
                'counts': {channel: count, ...},
                'total_applications': int
            }
        """
        
    def analyze_scout_effectiveness(self) -> Dict[str, Any]:
        """Analyze effectiveness of scout vs direct applications
        
        Returns:
            {
                'scout_ratio': float,
                'scout_vs_direct': {category: count, ...},
                'effectiveness_metrics': {...}
            }
        """
        
    def analyze_timeline(self) -> Dict[str, Any]:
        """Analyze temporal patterns in applications
        
        Returns:
            {
                'monthly_applications': {month: count, ...},
                'seasonal_patterns': {...},
                'peak_periods': [...]
            }
        """
        
    def analyze_demographics(self) -> Dict[str, Any]:
        """Analyze demographic patterns
        
        Returns:
            {
                'age_groups': {group: count, ...},
                'education': {degree: count, ...},
                'age_statistics': {...}
            }
        """
```

#### Evaluation Analyzer (`src/analysis/evaluation_analyzer.py`)

**Class**: `EvaluationAnalyzer`  
**Purpose**: Evaluation data analysis and scoring patterns

```python
class EvaluationAnalyzer:
    def generate_full_report(self) -> Dict[str, Any]:
        """Generate comprehensive evaluation analysis
        
        Returns:
            {
                'summary': {...},
                'pass_fail_patterns': {...},
                'score_distribution': {...},
                'evaluator_patterns': {...}
            }
        """
```

#### Keyword Analyzer (`src/analysis/keyword_analyzer.py`)

**Purpose**: Japanese text analysis with caching

```python
def analyze_interviewer_keywords(
    df: pd.DataFrame, 
    use_cache: bool = True
) -> Dict[str, Any]:
    """Analyze interviewer keyword patterns with caching
    
    Cache Strategy:
    - Hash-based cache keys using MD5 of DataFrame content
    - Cache location: cache/keyword_analysis/
    - Cache invalidation: Automatic on data change
    
    Japanese Text Processing:
    1. Janome tokenization with part-of-speech filtering
    2. Stop word removal (Japanese-specific)
    3. TF-IDF analysis for distinctive keywords
    4. Semantic categorization using sentence-transformers
    
    Returns:
        {
            'interviewer_analysis': {interviewer: analysis, ...},
            'comparison_data': {...},
            'summary': {...}
        }
    """

class KeywordAnalyzer:
    """Japanese text keyword analysis engine"""
    
    def preprocess_text(self, text: str) -> List[str]:
        """Preprocess Japanese text for analysis
        
        Steps:
        1. Clean text (remove special characters)
        2. Janome tokenization
        3. Part-of-speech filtering (nouns, verbs, adjectives)
        4. Stop word removal
        5. Length filtering (>2 characters)
        """
```

### 3. Web API Component (`webapp/backend/main.py`)

**Framework**: FastAPI with automatic OpenAPI documentation
**Purpose**: RESTful API for web dashboard

#### Application Configuration
```python
app = FastAPI(
    title="HR Analytics API",
    description="API for HR candidacy and evaluation data analysis", 
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production deployment
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static File Serving
app.mount("/static", StaticFiles(directory="webapp/static"), name="static")
```

#### Core API Endpoints Specification

##### Health and System Endpoints
```python
GET /api/health
Response: {
    "status": "healthy",
    "candidacy_data_loaded": boolean,
    "evaluation_data_loaded": boolean
}

GET /
Response: RedirectResponse to /static/index.html
```

##### Data Management Endpoints
```python
POST /api/upload/candidacy
Content-Type: multipart/form-data
Body: file (CSV/Excel/Numbers)
Response: {
    "status": "success",
    "message": string,
    "records_count": int,
    "columns": string[]
}

POST /api/upload/evaluation  
Content-Type: multipart/form-data
Body: file (CSV/Excel/Numbers)
Response: Similar to candidacy upload

POST /api/auto-load-data
Response: {
    "status": "success",
    "candidacy_loaded": boolean,
    "evaluation_loaded": boolean,
    "interviewer_loaded": boolean,
    "candidacy_records": int,
    "evaluation_records": int,
    "interviewer_records": int
}
```

##### Analysis Endpoints
```python
GET /api/analysis/candidacy?job_positions=position1,position2
Response: Complete candidacy analysis with filter metadata

GET /api/analysis/evaluation
Response: Complete evaluation analysis

GET /api/job-positions
Response: {
    "success": true,
    "job_positions": ["全て", "position1", "position2", ...],
    "count": int
}
```

##### Chart Data Endpoints
```python
GET /api/charts/application-channels?job_positions=filter
Response: {
    "type": "pie",
    "data": [{"name": string, "value": number}, ...],
    "title": string
}

GET /api/charts/timeline?job_positions=filter
Response: {
    "type": "line", 
    "data": [{"month": string, "applications": number}, ...],
    "title": string
}

GET /api/charts/demographics?job_positions=filter
Response: {
    "age_distribution": {...},
    "education_distribution": {...}
}
```

##### Keyword Analysis Endpoints
```python
POST /api/analysis/keywords
Response: Complete keyword analysis with caching

POST /api/analysis/keywords/precompute
Response: Force regeneration of keyword cache

GET /api/analysis/keywords/{interviewer_name}
Response: Keyword analysis for specific interviewer

GET /api/analysis/keywords/wordcloud/{interviewer_name}
Response: Word cloud data for interviewer

GET /api/analysis/keywords/comparison
Response: Cross-interviewer keyword comparison
```

##### Interviewer Data Endpoints
```python
POST /api/load-interviewer-data
Response: Load interviewer CSV data from data/passed_by_sab_results.csv

GET /api/interviewers
Response: List of all interviewers with evaluation counts

GET /api/interviewer/{interviewer_name}
Response: All evaluations by specific interviewer
```

### 4. Frontend Component (`webapp/static/app.js`)

**Architecture**: Class-based JavaScript SPA
**Purpose**: Interactive dashboard with real-time filtering

#### Main Application Class
```javascript
class HRAnalyticsApp {
    constructor() {
        this.baseURL = '';  // API base URL
        this.charts = {};   // Chart instances storage
        this.currentFilters = { jobPositions: ['全て'] };
        this.init();
    }
    
    async init() {
        // Initialize application
        // Load data automatically
        // Set up event handlers
        // Initialize UI components
    }
    
    // Chart management methods
    createPieChart(containerId, data, title)
    createLineChart(containerId, data, title) 
    createBarChart(containerId, data, title)
    createHorizontalBarChart(containerId, data, title)
    
    // Data loading methods
    async loadAnalysisData(filters = {})
    async loadChartData(chartType, filters = {})
    
    // Filter management
    updateFilters()
    applyFilters()
    
    // Tab management
    switchTab(tabName)
    initializeTabs()
}
```

#### UI Component Specifications
```javascript
// Multi-select filter component
class JobPositionFilter {
    constructor(containerId, onChangeCallback) {
        // Multi-select with "全て" option
        // Visual selection indicators
        // Filter application on change
    }
}

// Chart container management
class ChartManager {
    // Plotly.js chart lifecycle management
    // Responsive resizing
    // Data update without full redraw
}
```

### 5. CLI Component (`src/main.py`)

**Framework**: Click for command-line interface
**Purpose**: Batch processing and automation

#### Command Structure
```python
@click.group()
def cli():
    """HR Analysis System CLI"""

@cli.command()
@click.option('--data-dir', type=click.Path(exists=True))
@click.option('--output', default='reports/candidacy_analysis.json')
def analyze_candidacies(data_dir, output):
    """Analyze HERP candidacy data and output JSON report"""

@cli.command()
@click.option('--data-dir', type=click.Path(exists=True))
@click.option('--output', default='reports/evaluation_analysis.json')
def analyze_evaluations(data_dir, output):
    """Analyze HERP evaluation data and output JSON report"""

@cli.command()
@click.option('--data-dir', type=click.Path(exists=True))
def summary(data_dir):
    """Get quick summary of available data"""
```

## File System Structure

### Complete Directory Layout
```
hr-analysis/
├── src/                              # Core source code
│   ├── __init__.py
│   ├── main.py                       # CLI entry point
│   ├── data/                         # Data loading utilities
│   │   ├── __init__.py
│   │   ├── loader.py                 # Multi-format data loader
│   │   ├── herp_candidacies_at-2025-08-19 (1).csv    # Default data files
│   │   └── herp_evaluation_results_at-2025-08-19 (2).csv
│   ├── analysis/                     # Analysis engines
│   │   ├── __init__.py
│   │   ├── candidacy_analyzer.py     # Candidacy analysis
│   │   ├── evaluation_analyzer.py    # Evaluation analysis
│   │   └── keyword_analyzer.py       # Japanese keyword analysis
│   ├── models/                       # Data models (future expansion)
│   │   └── __init__.py
│   ├── utils/                        # Utility functions
│   │   └── __init__.py
│   └── visualization/                # Visualization utilities
│       └── __init__.py
├── webapp/                           # Web application
│   ├── backend/
│   │   ├── main.py                   # FastAPI application
│   │   └── cache/                    # Backend cache storage
│   │       └── keyword_analysis/     # Keyword analysis cache
│   └── static/                       # Frontend static files
│       ├── index.html                # Main web interface
│       ├── app.js                    # JavaScript application
│       └── styles.css                # CSS styles
├── data/                             # Input data directory
│   ├── herp_candidacies_at-2025-08-19 (1).csv
│   ├── herp_evaluation_results_at-2025-08-19 (2).csv
│   └── passed_by_sab_results.csv     # Interviewer data
├── docs/                             # Documentation
│   ├── technical/                    # Technical documentation
│   │   ├── SYSTEM_SPECIFICATIONS.md  # This document
│   │   ├── DATA_SPECIFICATIONS.md    # Data format specifications
│   │   ├── API_REFERENCE.md          # API documentation
│   │   └── DEPLOYMENT_SPECIFICATIONS.md
│   ├── development/                  # Development guides
│   │   ├── SETUP.md                  # Setup instructions
│   │   └── TESTING.md                # Testing guidelines
│   └── src/                          # Alternative data location
├── tests/                            # Test suite
│   ├── __init__.py
│   ├── test_loader.py                # Data loader tests
│   ├── unit/                         # Unit tests
│   ├── integration/                  # Integration tests
│   ├── e2e/                          # End-to-end tests
│   └── fixtures/                     # Test fixtures
├── cache/                            # Application cache
│   └── keyword_analysis/             # Keyword analysis cache files
├── reports/                          # Output reports
│   ├── candidacy_analysis.json       # CLI output
│   └── evaluation_analysis.json
├── planning-docs/                    # Project planning
│   └── ...                           # Planning documentation
├── requirements.txt                  # Production dependencies
├── requirements-core.txt             # Core dependencies only
├── requirements-webapp.txt           # Web application dependencies
├── pyproject.toml                    # Project configuration
├── Makefile                          # Build system
├── run.sh                            # CLI runner script
├── run-webapp.sh                     # Web application launcher
└── init.sh                           # Initial setup script
```

### Critical File Dependencies
```yaml
Core Dependencies:
  - src/main.py → src/data/loader.py → src/analysis/*
  - webapp/backend/main.py → src/* (all modules)
  - webapp/static/index.html → webapp/static/app.js

Data Flow Dependencies:
  - Default data location: src/data/ OR docs/src/
  - Cache location: cache/keyword_analysis/
  - Output location: reports/

Configuration Dependencies:
  - pyproject.toml → Build configuration
  - Makefile → Development workflow
  - requirements*.txt → Dependency management
```

## Configuration Requirements

### Python Environment Configuration

#### pyproject.toml Core Settings
```toml
[tool.poetry]
name = "hr-analysis"
version = "0.1.0"
description = "HR Analytics system for HERP candidacy and evaluation data analysis"
authors = ["Your Name <you@example.com>"]
packages = [{include = "src"}]

[tool.poetry.dependencies]
python = "^3.9"

# Development tools configuration
[tool.black]
line-length = 100
target-version = ['py39']

[tool.flake8]  
max-line-length = 100
exclude = [".git", "__pycache__", "build", "dist"]

[tool.mypy]
python_version = "3.9"
warn_return_any = true
disallow_untyped_defs = true
no_implicit_optional = true
strict_equality = true

[tool.pytest.ini_options]
addopts = "-ra -q --cov=src --cov-report=html --cov-report=term"
testpaths = ["tests"]
```

#### Dependency Management
```bash
# Production dependencies (requirements.txt)
pandas>=2.1.4
numpy>=1.26.4
fastapi>=0.104.1
uvicorn[standard]>=0.24.0
openpyxl>=3.1.0
numbers-parser>=4.0.0
scipy>=1.11.4
scikit-learn>=1.3.2
statsmodels>=0.14.1
Janome>=0.5.0
sentence-transformers>=2.7.0
click>=8.1.0
python-multipart>=0.0.6

# Development dependencies (add to requirements.txt or separate file)
pytest>=7.4.3
pytest-cov>=4.1.0
black>=23.12.1
flake8>=7.0.0
mypy>=1.7.1
```

### Environment Variables (Optional)
```bash
# Optional environment configuration
HR_ANALYSIS_DATA_DIR=/path/to/data     # Override default data directory
HR_ANALYSIS_CACHE_DIR=/path/to/cache   # Override cache location
HR_ANALYSIS_LOG_LEVEL=INFO             # Logging level
FASTAPI_ENV=development                 # Development vs production mode
```

### Web Server Configuration
```python
# Development server
uvicorn.run(
    "main:app",
    host="0.0.0.0", 
    port=8000,
    reload=True,      # Auto-reload on code changes
    log_level="info"
)

# Production server
uvicorn.run(
    "main:app",
    host="0.0.0.0",
    port=8000,
    workers=4,        # Multi-process for production
    reload=False,
    log_level="warning"
)
```

## Build System Specifications

### Makefile Commands
```makefile
# Environment setup
install:
	pip install -r requirements.txt
	python -m src.main --help  # Verify installation

dev:
	pip install -r requirements.txt
	pip install pytest pytest-cov black flake8 mypy

# Code quality
format:
	black src/ tests/ webapp/backend/

lint:
	flake8 src/ tests/ webapp/backend/
	mypy src/

# Testing
test:
	pytest tests/ -v

test-cov:
	pytest tests/ --cov=src --cov-report=html --cov-report=term

# Application execution
run:
	python -m src.main

webapp:
	cd webapp/backend && python main.py

# Analysis commands
analyze-candidacies:
	python -m src.main analyze-candidacies

analyze-evaluations: 
	python -m src.main analyze-evaluations

summary:
	python -m src.main summary

# Cleanup
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/
```

### Script Implementations

#### run.sh (CLI Interface)
```bash
#!/bin/bash
set -e

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Execute CLI command
python -m src.main "$@"
```

#### run-webapp.sh (Web Application)
```bash
#!/bin/bash
set -e

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Change to backend directory and run FastAPI server
cd webapp/backend
echo "Starting HR Analytics Web Application..."
echo "Access at: http://localhost:8000"
python main.py
```

#### init.sh (Initial Setup)
```bash
#!/bin/bash
set -e

echo "Initializing HR Analysis System..."

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# Create necessary directories
mkdir -p data reports cache/keyword_analysis

# Verify installation
python -m src.main --help

echo "Setup complete! Run './run.sh summary' to verify data loading."
echo "Run './run-webapp.sh' to start the web interface."
```

## Runtime Environment

### Python Runtime Requirements
```yaml
Python Version: ">=3.9, <4.0"
Recommended: "3.11"
Memory: "2GB+ RAM for large dataset processing"
CPU: "Multi-core recommended for parallel analysis"
Storage: "Minimal (cache grows with usage)"
```

### Operating System Compatibility
```yaml
Supported Platforms:
  - Linux (Ubuntu 20.04+, RHEL 8+)
  - macOS (10.15+)
  - Windows 10/11
  
Required Tools:
  - Python 3.9+ with pip
  - Git (for development)
  - Web browser (Chrome, Firefox, Safari, Edge)
```

### Memory and Performance Characteristics
```yaml
Startup Time:
  - CLI: <2 seconds
  - Web App: <5 seconds
  
Memory Usage:
  - Base application: ~50MB
  - With data loaded: ~200-500MB (depends on dataset size)
  - Keyword analysis cache: ~10-100MB
  
Performance Bottlenecks:
  - Initial keyword analysis (cached after first run)
  - Large file uploads (>100MB)
  - Complex filter combinations
```

### Network Requirements
```yaml
Web Application:
  - Port 8000 (configurable)
  - Localhost or internal network access
  
External Dependencies:
  - Plotly.js CDN (chart library)
  - Axios CDN (HTTP client)
  - Optional: Internet access for CDN resources
```

## Security Specifications

### Data Security
```yaml
Data Handling:
  - All data processing in-memory
  - No persistent database storage
  - Cache files stored locally only
  - File uploads processed in temporary files

Input Validation:
  - File type validation (CSV, Excel, Numbers only)
  - File size limits (configurable, default 100MB)
  - DataFrame validation after loading
  - API parameter validation via Pydantic
```

### Web Security
```yaml
CORS Configuration:
  - Development: Allow all origins (*)
  - Production: Configure specific origins
  
File Upload Security:
  - Temporary file processing only
  - Automatic cleanup after processing
  - Extension validation
  - Content type verification

API Security:
  - Input sanitization for all endpoints
  - Error message sanitization
  - No authentication required (internal use)
  - Rate limiting recommended for production
```

### Japanese Text Processing Security
```yaml
Text Input Validation:
  - Japanese character encoding validation (UTF-8)
  - Text length limits
  - Malicious pattern detection
  - Sanitization before analysis
```

## Performance Requirements

### Response Time Requirements
```yaml
API Endpoints:
  - Health check: <100ms
  - Data loading: <5s for typical files (<50MB)
  - Analysis endpoints: <2s with cache, <30s without cache
  - Chart data: <1s with filters
  
Web Interface:
  - Initial page load: <3s
  - Filter application: <1s
  - Chart updates: <500ms
```

### Throughput Requirements
```yaml
Concurrent Users: 
  - Development: Single user
  - Production: Up to 10 concurrent users
  
Data Processing:
  - Candidacy data: 10,000+ records
  - Evaluation data: 50,000+ records
  - Real-time filtering on full datasets
```

### Caching Strategy
```yaml
Keyword Analysis Cache:
  - Location: cache/keyword_analysis/
  - Key generation: MD5 hash of DataFrame content
  - Invalidation: Automatic on data change
  - Storage format: JSON
  - Compression: None (readable format preferred)

API Response Caching:
  - In-memory caching for analysis results
  - Cache lifetime: Until data change
  - Memory-based, not persistent
```

### Optimization Techniques
```yaml
DataFrame Operations:
  - Use vectorized pandas operations
  - Optimize data types (category vs object)
  - Lazy evaluation where possible
  
Japanese Text Processing:
  - Batch tokenization for multiple texts
  - Reuse Janome analyzer instance
  - Cache intermediate processing results

Web Interface:
  - Minimize chart redraws
  - Use Plotly.js reactive updates
  - Debounce filter changes
```

This completes the comprehensive SYSTEM_SPECIFICATIONS.md document. The system is now fully specified for reconstruction by another developer.