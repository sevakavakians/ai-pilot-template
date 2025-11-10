# PROJECT OVERVIEW

## Project Information
**Name**: HR Analytics System  
**Description**: Advanced HR candidacy and evaluation data analysis platform with web dashboard  
**Purpose**: Comprehensive analysis of HERP (hiring platform) data including candidate applications, evaluation patterns, and interviewer behavior analysis  
**Status**: Production-ready with full-featured web application  

## Technology Stack

### Backend Architecture
- **Primary Framework**: FastAPI 0.104.1
- **Server**: Uvicorn with ASGI (async support)
- **Language**: Python 3.9+ (optimized for 3.11)
- **API Design**: RESTful APIs with automatic OpenAPI documentation

### Data Processing Stack
- **Data Manipulation**: pandas 2.1.4, numpy 1.26.4
- **File Support**: CSV, Excel (openpyxl), Apple Numbers (numbers-parser)
- **Statistical Analysis**: scipy 1.11.4, scikit-learn 1.3.2, statsmodels 0.14.1
- **Text Processing**: Janome 0.5.0 (Japanese), sentence-transformers 2.7.0

### Frontend Architecture
- **Framework**: Vanilla JavaScript (ES6+)
- **Visualization**: Plotly.js for interactive charts
- **HTTP Client**: Axios for API communication
- **Architecture**: Single-page application with modular class structure

### Development Toolchain
- **Testing**: pytest 7.4.3 with coverage (pytest-cov 4.1.0)
- **Code Quality**: black 23.12.1, flake8 7.0.0, mypy 1.7.1
- **Build System**: Make-based with virtual environment support
- **Jupyter Support**: Full notebook integration for data exploration

## Key Features

### 1. Comprehensive Data Analysis
- **Candidacy Analysis**: Application channel effectiveness, scout vs direct applications, job position analytics
- **Evaluation Analysis**: Score distributions, evaluator patterns, pass/fail trends
- **Timeline Analysis**: Monthly application trends, seasonal patterns
- **Demographics Analysis**: Age distribution, education background analysis

### 2. Advanced Web Dashboard
- **Multi-tab Interface**: Candidacy Overview, Interviewer Analysis, Keyword Analysis
- **Interactive Charts**: Pie charts, line graphs, bar charts, horizontal bars
- **Real-time Filtering**: Job position multiselect with dynamic data updates
- **File Upload**: Drag-and-drop support for CSV, Excel, and Numbers files

### 3. Sophisticated Keyword Analysis
- **Japanese Text Processing**: Janome tokenizer with morphological analysis
- **TF-IDF Analysis**: Distinctive keyword identification per interviewer
- **Semantic Categorization**: ML-based evaluation aspect categorization
- **Comparison Analytics**: Cross-interviewer behavior analysis
- **Caching System**: Performance-optimized analysis with persistent cache

### 4. Production-Ready Features
- **Auto-data Loading**: Automatic detection and loading of existing data files
- **CORS Support**: Configurable cross-origin resource sharing
- **Health Checks**: API health monitoring endpoints
- **Error Handling**: Comprehensive error management with user feedback
- **Performance Optimization**: Cached analysis results and efficient data processing

## Architecture Overview

### System Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend API   │    │   Data Layer    │
│  (JavaScript)   │◄──►│   (FastAPI)     │◄──►│   (pandas)      │
│                 │    │                 │    │                 │
│ • Dashboard     │    │ • REST APIs     │    │ • CSV/Excel     │
│ • Charts        │    │ • File Upload   │    │ • Numbers       │
│ • Filtering     │    │ • Analysis      │    │ • Preprocessing │
│ • Multiselect   │    │ • Caching       │    │ • Validation    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Analysis Core  │
                       │                 │
                       │ • Candidacy     │
                       │ • Evaluation    │ 
                       │ • Keywords      │
                       │ • Statistics    │
                       └─────────────────┘
```

### Data Flow Architecture
```
Input Sources → Data Loader → Analysis Engines → API Endpoints → Frontend Dashboard
     │               │              │                 │               │
CSV/Excel      Preprocessing   Candidacy      REST APIs     Interactive
Numbers        Validation      Evaluation     Caching       Visualizations
Upload         Type Conv.      Keywords       CORS          Filtering
Auto-detect    Clean Data      Statistics     Health        Real-time
```

## Current Capabilities

### Data Processing
- **Multi-format Support**: CSV, Excel (.xlsx, .xls), Apple Numbers (.numbers)
- **Auto-detection**: Intelligent file location and format detection
- **Data Preprocessing**: Type conversion, date parsing, missing value handling
- **Job Position Filtering**: Dynamic filtering with multiselect UI

### Analysis Modules
1. **CandidacyAnalyzer**: Application channels, scout effectiveness, timeline trends
2. **EvaluationAnalyzer**: Score distributions, evaluator patterns, stage analysis
3. **KeywordAnalyzer**: Japanese text processing, TF-IDF, semantic categorization

### Web Application
- **Production Server**: FastAPI with Uvicorn (async, high-performance)
- **Static File Serving**: Integrated static file management
- **API Documentation**: Automatic OpenAPI/Swagger documentation
- **Real-time Updates**: Dynamic chart updates based on filters

### Japanese Language Support
- **Morphological Analysis**: Janome tokenizer for proper Japanese text segmentation
- **Stop Word Filtering**: Japanese-specific stop word removal
- **Character Handling**: Unicode support for Japanese text processing
- **Semantic Analysis**: Multilingual sentence transformers for Japanese

## Development Workflow

### Build and Development
```bash
# Development setup
make dev                    # Install dev dependencies
make install               # Install production dependencies

# Code quality
make lint                  # Run flake8 + mypy
make format               # Format with black
make test                 # Run full test suite

# Application execution  
make run                  # CLI interface
make webapp              # Launch web application
./run-webapp.sh          # Alternative web launcher
```

### Analysis Commands
```bash
# CLI analysis
./run.sh summary                   # Data overview
./run.sh analyze-candidacies      # Candidacy analysis
./run.sh analyze-evaluations      # Evaluation analysis

# Web application
./run-webapp.sh                   # Full web dashboard
```

## Project Structure

### Core Directories
- `/src/` - Core analysis engine and data processing
- `/webapp/backend/` - FastAPI application and API endpoints
- `/webapp/static/` - Frontend JavaScript application
- `/data/` - Sample data files and inputs
- `/tests/` - Comprehensive test suite
- `/docs/` - Technical documentation and guides
- `/planning-docs/` - Project planning and architecture docs

### Key Files
- `webapp/backend/main.py` - FastAPI application entry point
- `webapp/static/app.js` - Frontend application class
- `src/main.py` - CLI interface and analysis orchestration
- `src/data/loader.py` - Multi-format data loading utilities
- `src/analysis/` - Analysis engine modules
- `requirements-webapp.txt` - Web application dependencies
- `Makefile` - Build system and development commands

## Configuration and Environment

### Python Environment
- **Minimum Version**: Python 3.9
- **Recommended**: Python 3.11 (optimized for performance)
- **Virtual Environment**: Required for dependency isolation

### Data Requirements
- **Candidacy Data**: HERP candidate application export files
- **Evaluation Data**: HERP evaluation results export files
- **Interviewer Data**: Optional interviewer response analysis files
- **Supported Formats**: CSV, Excel, Apple Numbers

### Browser Compatibility
- **Modern Browsers**: Chrome, Firefox, Safari, Edge (ES6+ support required)
- **JavaScript Dependencies**: Plotly.js, Axios (loaded via CDN)
- **Responsive Design**: Desktop and tablet optimized

## Deployment Architecture

### Single-Server Deployment
- **Backend**: FastAPI server on port 8000
- **Frontend**: Served as static files from FastAPI
- **Database**: File-based (CSV/Excel) with in-memory processing
- **Caching**: File-based keyword analysis cache

### Resource Requirements
- **Memory**: 2GB+ RAM for large dataset processing
- **Storage**: Minimal (analysis results cached locally)
- **CPU**: Multi-core recommended for parallel analysis
- **Network**: Localhost or internal network deployment

This system represents a production-ready HR analytics platform with sophisticated Japanese text processing, interactive visualizations, and comprehensive data analysis capabilities.