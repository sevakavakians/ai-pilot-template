# API SPECIFICATIONS

**Document Version**: 1.0  
**Last Updated**: 2025-11-10  
**Purpose**: Complete API specifications for HR-analysis system reconstruction

## Table of Contents

1. [API Overview](#api-overview)
2. [Authentication and Security](#authentication-and-security)
3. [Base Configuration](#base-configuration)
4. [Health and System Endpoints](#health-and-system-endpoints)
5. [Data Management Endpoints](#data-management-endpoints)
6. [Analysis Endpoints](#analysis-endpoints)
7. [Chart Data Endpoints](#chart-data-endpoints)
8. [Interviewer Analysis Endpoints](#interviewer-analysis-endpoints)
9. [Keyword Analysis Endpoints](#keyword-analysis-endpoints)
10. [Error Handling](#error-handling)
11. [Response Schemas](#response-schemas)
12. [Integration Guidelines](#integration-guidelines)

## API Overview

### Framework and Technology
```yaml
Framework: FastAPI 0.104.1
Server: Uvicorn ASGI server
Documentation: Auto-generated OpenAPI/Swagger
Base URL: http://localhost:8000 (development)
Content Type: application/json (primary)
File Upload: multipart/form-data
```

### API Design Principles
```yaml
RESTful Design: Following REST conventions
Stateless: No server-side session management
JSON-First: Primary response format is JSON
Error Consistency: Standardized error response format
Auto-Documentation: OpenAPI schema generation
CORS Enabled: Configurable cross-origin support
```

### API Versioning
```yaml
Current Version: 1.0.0
Versioning Strategy: URL path versioning (/api/v1/...)
Note: Current implementation uses /api/ without explicit version
Future Consideration: Implement /api/v1/ for backward compatibility
```

## Authentication and Security

### Authentication
```yaml
Current Implementation: None (internal use)
Future Considerations:
  - API Key authentication for production
  - JWT tokens for user sessions
  - Role-based access control
  
Security Headers:
  CORS: Configurable origin restrictions
  Content-Type: Strict validation
  File Upload: Size and type restrictions
```

### CORS Configuration
```python
# Current CORS setup (modify for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # Production: specify origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Input Validation
```yaml
File Upload Validation:
  - File size limits: 100MB default
  - Allowed file types: .csv, .xlsx, .xls, .numbers
  - Content type verification
  - Malicious file detection

Parameter Validation:
  - Pydantic models for request validation
  - Type checking for all inputs
  - SQL injection prevention
  - XSS protection for text inputs
```

## Base Configuration

### FastAPI Application Setup
```python
app = FastAPI(
    title="HR Analytics API",
    description="API for HR candidacy and evaluation data analysis",
    version="1.0.0",
    docs_url="/docs",           # Swagger UI
    redoc_url="/redoc",         # ReDoc interface
    openapi_url="/openapi.json" # OpenAPI schema
)
```

### Static File Serving
```yaml
Mount Path: /static
Directory: webapp/static
Files Served:
  - index.html (main application)
  - app.js (JavaScript application)
  - styles.css (CSS styles)
```

### Global State Management
```yaml
In-Memory Storage:
  candidacy_data: pandas.DataFrame or None
  evaluation_data: pandas.DataFrame or None  
  candidacy_analysis: Dict[str, Any] or None
  evaluation_analysis: Dict[str, Any] or None
  interviewer_data: pandas.DataFrame or None

Note: Data is stored in-memory for performance
Limitation: Data lost on server restart
Production Consideration: Implement persistent storage
```

## Health and System Endpoints

### GET /
**Purpose**: Redirect to main application interface

**Response**: HTTP 302 Redirect
```http
HTTP/1.1 302 Found
Location: /static/index.html
```

### GET /api/health
**Purpose**: Health check and system status

**Request**: None

**Response**: JSON
```json
{
  "status": "healthy",
  "candidacy_data_loaded": true,
  "evaluation_data_loaded": false,
  "timestamp": "2025-11-10T12:00:00Z"
}
```

**Response Schema**:
```yaml
status: string (enum: "healthy", "degraded", "unhealthy")
candidacy_data_loaded: boolean
evaluation_data_loaded: boolean
timestamp: string (ISO 8601 format)
```

**Error Responses**: None (always returns 200)

## Data Management Endpoints

### POST /api/upload/candidacy
**Purpose**: Upload candidacy data file

**Request**:
```http
POST /api/upload/candidacy
Content-Type: multipart/form-data

file: <candidacy_file.csv>
```

**Supported File Types**: .csv, .xlsx, .xls, .numbers

**Request Validation**:
- File must be provided
- File extension must be allowed
- File size must be under limit (100MB default)

**Processing Flow**:
1. Save uploaded file to temporary location
2. Load data using HERPDataLoader
3. Run candidacy analysis
4. Store in global state
5. Clean up temporary file

**Success Response** (200):
```json
{
  "status": "success",
  "message": "Candidacy data uploaded successfully",
  "records_count": 1500,
  "columns": [
    "応募ID", "応募時刻", "名前", "年齢", 
    "応募経路", "職種", "選考ステップ"
  ]
}
```

**Error Responses**:
```json
// 400 - No file provided
{
  "detail": "No file selected"
}

// 400 - Invalid file type  
{
  "detail": "Unsupported file type. Allowed: .csv, .xlsx, .xls, .numbers"
}

// 500 - Processing error
{
  "detail": "Error processing file: <error_message>"
}
```

### POST /api/upload/evaluation
**Purpose**: Upload evaluation data file

**Request/Response**: Same format as candidacy upload

**Processing Differences**:
- Uses EvaluationAnalyzer instead of CandidacyAnalyzer
- Different default filename pattern
- Different validation rules

### POST /api/auto-load-data
**Purpose**: Auto-load existing data files from default locations

**Request**: None (POST with empty body)

**Processing Flow**:
1. Attempt to load candidacy data from default locations
2. Attempt to load evaluation data from default locations  
3. Attempt to load interviewer data from data/passed_by_sab_results.csv
4. Return summary of loading results

**Success Response** (200):
```json
{
  "status": "success",
  "candidacy_loaded": true,
  "evaluation_loaded": false,
  "interviewer_loaded": true,
  "candidacy_records": 1500,
  "evaluation_records": 0,
  "interviewer_records": 200
}
```

**Partial Success Response** (200):
```json
{
  "status": "partial_success",
  "candidacy_loaded": true,
  "evaluation_loaded": false,
  "interviewer_loaded": false,
  "candidacy_records": 1500,
  "evaluation_records": 0,
  "interviewer_records": 0
}
```

## Analysis Endpoints

### GET /api/analysis/candidacy
**Purpose**: Get candidacy analysis results with optional filtering

**Request Parameters**:
```yaml
job_positions: string (optional)
  Format: Comma-separated list of job positions
  Example: "B-03_リードデザイナー,B-02_事業部VPoE候補"
  Special Value: "全て" or omitted for all positions
```

**Processing Flow**:
1. Parse job_positions parameter
2. Load candidacy data (filtered if positions specified)
3. Run CandidacyAnalyzer on filtered data
4. Add filter metadata to results
5. Return comprehensive analysis

**Success Response** (200):
```json
{
  "summary": {
    "total_applications": 1500,
    "date_range": {
      "start": "2025-01-01T00:00:00Z",
      "end": "2025-08-19T23:59:59Z"
    },
    "unique_job_positions": 15
  },
  "application_channels": {
    "percentage": {
      "ビズリーチ": 65.5,
      "ダイレクト": 20.3,
      "リファラル": 14.2
    },
    "counts": {
      "ビズリーチ": 983,
      "ダイレクト": 305,
      "リファラル": 212
    }
  },
  "scout_effectiveness": {
    "scout_ratio": 45.2,
    "scout_vs_direct": {
      "スカウト": 678,
      "応募": 822
    }
  },
  "timeline": {
    "monthly_applications": {
      "2025-01": 120,
      "2025-02": 145,
      "2025-03": 189
    }
  },
  "demographics": {
    "age_groups": {
      "20代": 450,
      "30代": 650,
      "40代": 350,
      "50代以上": 50
    },
    "education": {
      "大学卒": 800,
      "大学院修士": 400,
      "大学院博士": 100
    }
  },
  "filter": {
    "job_positions": "B-03_リードデザイナー",
    "filter_display": "1個の職種",
    "filtered_records": 150
  }
}
```

**Error Responses**:
```json
// 404 - No data available
{
  "detail": "No data found for job positions: <positions>"
}

// 500 - Analysis error
{
  "detail": "Analysis failed: <error_message>"
}
```

### GET /api/analysis/evaluation
**Purpose**: Get evaluation analysis results

**Request**: None

**Success Response** (200):
```json
{
  "summary": {
    "total_evaluations": 5000,
    "unique_evaluators": 25,
    "evaluation_forms": 8
  },
  "pass_fail_patterns": {
    "summary": {
      "passed": 1200,
      "failed": 3800,
      "pass_rate": 24.0
    },
    "by_evaluator": {
      "新田 智啓 Datachain": {
        "passed": 45,
        "failed": 55,
        "pass_rate": 45.0
      }
    }
  },
  "score_distribution": {
    "overall_statistics": {
      "mean": 2.4,
      "median": 2.0,
      "std": 1.1
    },
    "grade_distribution": {
      "S": 150,
      "A": 1050,
      "B": 3200,
      "C": 600
    }
  }
}
```

**Error Response**:
```json
// 404 - No evaluation data
{
  "detail": "No evaluation analysis available. Please upload data first."
}
```

### GET /api/job-positions
**Purpose**: Get available job positions for filtering

**Request**: None

**Success Response** (200):
```json
{
  "success": true,
  "job_positions": [
    "全て",
    "B-01_エンジニアリングマネージャ",
    "B-02_事業部VPoE候補", 
    "B-03_リードデザイナー（UI/UXデザイナー）",
    "B-04_フルスタックエンジニア",
    "B-05_ブロックチェーンエンジニア"
  ],
  "count": 5
}
```

**Error Response**:
```json
// 500 - Error retrieving positions
{
  "detail": "Failed to get job positions: <error_message>"
}
```

## Chart Data Endpoints

### GET /api/charts/application-channels
**Purpose**: Get application channels chart data

**Request Parameters**:
```yaml
job_positions: string (optional)
  Same format as analysis endpoints
```

**Success Response** (200):
```json
{
  "type": "pie",
  "data": [
    {"name": "ビズリーチ", "value": 65.5},
    {"name": "ダイレクト", "value": 20.3},
    {"name": "リファラル", "value": 14.2}
  ],
  "title": "応募チャネル分布 (2個の職種)"
}
```

### GET /api/charts/timeline
**Purpose**: Get timeline chart data

**Request Parameters**: Same as application-channels

**Success Response** (200):
```json
{
  "type": "line",
  "data": [
    {"month": "2025-01", "applications": 120},
    {"month": "2025-02", "applications": 145},
    {"month": "2025-03", "applications": 189}
  ],
  "title": "月別応募数推移 (2個の職種)"
}
```

### GET /api/charts/demographics
**Purpose**: Get demographics chart data

**Request Parameters**: Same as other chart endpoints

**Success Response** (200):
```json
{
  "age_distribution": {
    "type": "bar",
    "data": [
      {"group": "20代", "count": 450},
      {"group": "30代", "count": 650},
      {"group": "40代", "count": 350}
    ],
    "title": "年齢分布 (2個の職種)"
  },
  "education_distribution": {
    "type": "horizontal_bar", 
    "data": [
      {"education": "大学卒", "count": 800},
      {"education": "大学院修士", "count": 400},
      {"education": "大学院博士", "count": 100}
    ],
    "title": "学歴分布（Top 10） (2個の職種)"
  }
}
```

## Interviewer Analysis Endpoints

### POST /api/load-interviewer-data
**Purpose**: Load interviewer data from CSV file

**Request**: None (POST with empty body)

**Processing**: Loads data/passed_by_sab_results.csv

**Success Response** (200):
```json
{
  "success": true,
  "message": "Interviewer data loaded successfully",
  "data": [
    {
      "応募ID": "2fd2e4e6-2e5d-46e4-b51e-e68ee872094c",
      "応募者名": "Ashri Ankit",
      "評価者名": "松宮 康二",
      "回答": "総合評価の内容..."
    }
  ],
  "summary": {
    "total_interviewers": 15,
    "total_responses": 200,
    "total_candidates": 80
  }
}
```

**Error Response**:
```json
// 404 - File not found
{
  "detail": "Interviewer data file not found"
}

// 500 - Loading error
{
  "detail": "Error loading data: <error_message>"
}
```

### GET /api/interviewers
**Purpose**: Get list of all interviewers

**Request**: None

**Success Response** (200):
```json
{
  "interviewers": [
    {
      "name": "松宮 康二",
      "evaluation_count": 25
    },
    {
      "name": "新田 智啓 Datachain", 
      "evaluation_count": 18
    }
  ],
  "total_evaluators": 15
}
```

**Error Response**:
```json
// 404 - No data loaded
{
  "detail": "No interviewer data loaded"
}
```

### GET /api/interviewer/{interviewer_name}
**Purpose**: Get evaluations by specific interviewer

**Path Parameters**:
```yaml
interviewer_name: string
  Example: "松宮 康二"
  Encoding: URL-encoded for special characters
```

**Success Response** (200):
```json
{
  "interviewer": "松宮 康二",
  "total_evaluations": 25,
  "evaluations": [
    {
      "candidate_id": "2fd2e4e6-2e5d-46e4-b51e-e68ee872094c",
      "candidate_name": "Ashri Ankit",
      "evaluation_date": "2025/4/17 18:45",
      "form_name": "正社員本選考",
      "question_type": "総合評価",
      "question_description": "総評、強み、懸念点を記載",
      "response": "### １．総評\n- SよりのAという評価..."
    }
  ]
}
```

**Error Response**:
```json
// 404 - Interviewer not found
{
  "detail": "No evaluations found for interviewer: <name>"
}
```

### GET /api/interviewer-analytics
**Purpose**: Get analytics about all interviewers

**Success Response** (200):
```json
{
  "summary": {
    "total_evaluations": 200,
    "total_candidates": 80,
    "total_interviewers": 15
  },
  "evaluator_distribution": {
    "松宮 康二": 25,
    "新田 智啓 Datachain": 18,
    "加藤 慶一": 15
  },
  "question_types": {
    "総合評価": 120,
    "技術評価": 80,
    "カルチャーフィット": 60
  },
  "monthly_evaluations": {
    "2025-04": 45,
    "2025-05": 38,
    "2025-06": 42
  }
}
```

## Keyword Analysis Endpoints

### POST /api/analysis/keywords
**Purpose**: Analyze keywords for all interviewers using cache

**Request**: None (POST with empty body)

**Processing**:
1. Check cache validity using data hash
2. Load cached results if available
3. Perform full keyword analysis if cache miss
4. Return comprehensive keyword analysis

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "interviewer_analysis": {
      "松宮 康二": {
        "keywords": ["技術", "経験", "チーム", "リーダーシップ"],
        "tfidf_scores": {
          "技術": 0.85,
          "経験": 0.72,
          "チーム": 0.65
        },
        "categorized_keywords": {
          "technical": ["技術", "開発", "設計"],
          "soft_skills": ["リーダーシップ", "コミュニケーション"],
          "cultural_fit": ["チーム", "協調"]
        },
        "evaluation_count": 25,
        "distinctive_keywords": ["アーキテクチャ", "スケール"]
      }
    },
    "comparison_data": {
      "global_keywords": ["技術", "経験", "チーム"],
      "interviewer_similarities": {
        "松宮 康二_新田 智啓 Datachain": 0.75
      }
    },
    "summary": {
      "total_interviewers": 15,
      "total_keywords": 150,
      "analysis_time_ms": 1500
    }
  },
  "message": "Keyword analysis completed (cached result may be used)"
}
```

### POST /api/analysis/keywords/precompute
**Purpose**: Force regeneration of keyword analysis cache

**Request**: None

**Processing**:
1. Ignore existing cache
2. Perform full keyword analysis for all interviewers
3. Save new cache files
4. Return summary of analysis

**Success Response** (200):
```json
{
  "success": true,
  "message": "Keyword analysis precomputed for 15 interviewers",
  "interviewers_analyzed": 15
}
```

### GET /api/analysis/keywords/{interviewer_name}
**Purpose**: Get keyword analysis for specific interviewer

**Path Parameters**:
```yaml
interviewer_name: string (URL-encoded)
```

**Success Response** (200):
```json
{
  "success": true,
  "interviewer": "松宮 康二",
  "data": {
    "keywords": ["技術", "経験", "チーム"],
    "tfidf_scores": {
      "技術": 0.85,
      "経験": 0.72
    },
    "categorized_keywords": {
      "technical": ["技術", "開発"],
      "soft_skills": ["リーダーシップ"]
    },
    "evaluation_count": 25,
    "distinctive_keywords": ["アーキテクチャ"]
  }
}
```

### GET /api/analysis/keywords/wordcloud/{interviewer_name}
**Purpose**: Get word cloud data for specific interviewer

**Success Response** (200):
```json
{
  "success": true,
  "interviewer": "松宮 康二",
  "wordcloud_data": [
    {"text": "技術", "value": 25},
    {"text": "経験", "value": 18},
    {"text": "チーム", "value": 15},
    {"text": "リーダーシップ", "value": 12}
  ]
}
```

### GET /api/analysis/keywords/comparison
**Purpose**: Get keyword comparison across all interviewers

**Success Response** (200):
```json
{
  "success": true,
  "comparison_data": {
    "global_keywords": [
      {"keyword": "技術", "frequency": 150},
      {"keyword": "経験", "frequency": 120}
    ],
    "interviewer_clusters": {
      "technical_focused": ["松宮 康二", "新田 智啓 Datachain"],
      "soft_skills_focused": ["加藤 慶一"]
    }
  },
  "summary": {
    "total_unique_keywords": 250,
    "average_keywords_per_interviewer": 16.7
  }
}
```

## Error Handling

### HTTP Status Codes
```yaml
200 OK: Successful operation
302 Found: Redirect (root endpoint only)
400 Bad Request: Client error (invalid input)
404 Not Found: Resource not found
422 Unprocessable Entity: Validation error
500 Internal Server Error: Server error
```

### Error Response Format
```json
{
  "detail": "Human-readable error message"
}
```

### Specific Error Scenarios

#### File Upload Errors
```json
// No file provided
{
  "detail": "No file selected"
}

// Invalid file type
{
  "detail": "Unsupported file type. Allowed: .csv, .xlsx, .xls, .numbers"
}

// File processing error
{
  "detail": "Error processing file: Invalid CSV format on line 15"
}
```

#### Data Not Available Errors
```json
// No data loaded
{
  "detail": "No candidacy data loaded"
}

// Analysis not available
{
  "detail": "No evaluation analysis available. Please upload data first."
}

// Filtered results empty
{
  "detail": "No data found for job positions: B-99_NonExistent"
}
```

#### Analysis Errors
```json
// Analysis failure
{
  "detail": "Analysis failed: Unable to process Japanese text"
}

// Keyword analysis failure
{
  "detail": "Keyword analysis failed: Janome tokenizer error"
}
```

### Error Logging
```yaml
Client Errors (4xx): Log at WARNING level
Server Errors (5xx): Log at ERROR level
Include Context: Request details, user input, stack trace
Sanitize Logs: Remove sensitive data from log messages
```

## Response Schemas

### Common Response Elements
```yaml
success: boolean (optional, for operation status)
message: string (optional, human-readable message)
data: object (main response content)
timestamp: string (ISO 8601, for time-sensitive data)
```

### Data Summary Schema
```yaml
total_records: integer
columns: string[] (list of column names)
date_range: object
  start: string (ISO 8601 datetime)
  end: string (ISO 8601 datetime)
```

### Chart Data Schema
```yaml
type: string (enum: "pie", "line", "bar", "horizontal_bar")
data: array of objects (format depends on chart type)
title: string (localized chart title)

# Pie Chart Data Format
data: [
  {
    "name": string,
    "value": number
  }
]

# Line Chart Data Format  
data: [
  {
    "month": string (YYYY-MM format),
    "applications": integer
  }
]

# Bar Chart Data Format
data: [
  {
    "group": string,
    "count": integer
  }
]
```

### Filter Metadata Schema
```yaml
filter: object
  job_positions: string (original filter parameter)
  filter_display: string (human-readable filter description)
  filtered_records: integer (number of records after filtering)
```

## Integration Guidelines

### Frontend Integration

#### JavaScript API Client Pattern
```javascript
class HRAnalyticsAPI {
  constructor(baseURL = '') {
    this.baseURL = baseURL;
    this.axios = axios.create({
      baseURL: baseURL,
      timeout: 30000
    });
  }
  
  async uploadCandidacyFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await this.axios.post('/api/upload/candidacy', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  }
  
  async getCandidacyAnalysis(jobPositions = []) {
    const params = jobPositions.length > 0 ? 
      { job_positions: jobPositions.join(',') } : {};
    
    const response = await this.axios.get('/api/analysis/candidacy', { params });
    return response.data;
  }
}
```

#### Error Handling Pattern
```javascript
async function handleAPICall(apiFunction) {
  try {
    const result = await apiFunction();
    return { success: true, data: result };
  } catch (error) {
    if (error.response) {
      // API error response
      return { 
        success: false, 
        error: error.response.data.detail || 'API Error'
      };
    } else {
      // Network or other error
      return { 
        success: false, 
        error: 'Network error or server unavailable'
      };
    }
  }
}
```

### CLI Integration

#### Python CLI Client Pattern
```python
import requests
import json

class HRAnalyticsClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        
    def auto_load_data(self) -> dict:
        response = requests.post(f"{self.base_url}/api/auto-load-data")
        response.raise_for_status()
        return response.json()
        
    def get_candidacy_analysis(self, job_positions: list = None) -> dict:
        params = {}
        if job_positions:
            params['job_positions'] = ','.join(job_positions)
            
        response = requests.get(
            f"{self.base_url}/api/analysis/candidacy", 
            params=params
        )
        response.raise_for_status()
        return response.json()
```

### Performance Considerations

#### Request Optimization
```yaml
Caching Strategy:
  - Use keyword analysis cache for repeated requests
  - Implement client-side caching for static data
  - Cache chart data for filter combinations

Request Batching:
  - Combine multiple chart requests where possible
  - Use job position filters to reduce data processing

Timeout Handling:
  - Default timeout: 30 seconds
  - Keyword analysis: Up to 60 seconds
  - File upload: Up to 120 seconds
```

#### Rate Limiting (Production)
```yaml
Recommended Limits:
  Upload endpoints: 5 requests per minute
  Analysis endpoints: 10 requests per minute
  Chart endpoints: 30 requests per minute
  Health check: No limit

Implementation:
  - Use slowapi or similar middleware
  - Store rate limits in Redis or memory
  - Return 429 Too Many Requests when exceeded
```

### Development and Testing

#### API Testing Strategy
```python
# Example test using pytest and requests
def test_candidacy_upload(test_client, sample_csv_file):
    with open(sample_csv_file, 'rb') as f:
        response = test_client.post(
            '/api/upload/candidacy',
            files={'file': f}
        )
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'success'
    assert data['records_count'] > 0
```

#### OpenAPI Documentation
```yaml
Access URLs:
  Swagger UI: http://localhost:8000/docs
  ReDoc: http://localhost:8000/redoc
  OpenAPI JSON: http://localhost:8000/openapi.json

Features:
  - Interactive API testing
  - Request/response examples
  - Schema documentation
  - Authentication testing (when implemented)
```

This completes the comprehensive API_SPECIFICATIONS.md document. All API endpoints, request/response formats, and integration patterns are now fully specified for system reconstruction.