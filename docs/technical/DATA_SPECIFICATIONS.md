# DATA SPECIFICATIONS

**Document Version**: 1.0  
**Last Updated**: 2025-11-10  
**Purpose**: Complete data format specifications for HR-analysis system reconstruction

## Table of Contents

1. [Data Overview](#data-overview)
2. [Candidacy Data Specifications](#candidacy-data-specifications)
3. [Evaluation Data Specifications](#evaluation-data-specifications)
4. [Interviewer Data Specifications](#interviewer-data-specifications)
5. [Data Validation Rules](#data-validation-rules)
6. [Data Processing Pipeline](#data-processing-pipeline)
7. [File Format Specifications](#file-format-specifications)
8. [Data Quality Requirements](#data-quality-requirements)
9. [Error Handling Specifications](#error-handling-specifications)
10. [Cache Data Specifications](#cache-data-specifications)

## Data Overview

### Data Sources
The HR-analysis system processes three primary data sources from HERP platform:

1. **Candidacy Data**: Application information and candidate details
2. **Evaluation Data**: Interview feedback and assessment results  
3. **Interviewer Data**: Detailed interview responses and evaluator feedback

### Data Volume Characteristics
```yaml
Typical Data Volumes:
  Candidacy Records: 1,000 - 50,000 per export
  Evaluation Records: 5,000 - 200,000 per export
  Interviewer Records: 500 - 10,000 per export
  
Processing Requirements:
  Memory Usage: 50-500MB per dataset
  Processing Time: <30 seconds for typical volumes
  Real-time Filtering: Support for full dataset filtering
```

### Data Flow Architecture
```
HERP Platform Export → File Upload/Auto-load → Data Validation → 
Preprocessing → Analysis Engine → Cache Storage → API Response
```

## Candidacy Data Specifications

### File Information
```yaml
Default Filename: "herp_candidacies_at-2025-08-19 (1).csv"
Alternative Locations:
  - src/data/
  - docs/src/
  - Custom path via parameter
  
Supported Formats:
  - CSV (UTF-8 encoding)
  - Excel (.xlsx, .xlsm, .xls)
  - Apple Numbers (.numbers)
```

### Schema Specification

#### Core Candidacy Schema
```yaml
Column Name: 応募ID (Application ID)
  Data Type: string (UUID format)
  Required: true
  Format: "05adf6bb-6e80-46d4-8cb8-662a6fbe463e"
  Purpose: Primary key for candidacy record
  Validation: UUID v4 format
  
Column Name: 応募時刻 (Application Time)
  Data Type: datetime
  Required: true
  Format: "YYYY/MM/DD HH:MM"
  Example: "2025/03/04 17:25"
  Preprocessing: Convert to pandas datetime
  Timezone: JST (assumed)
  
Column Name: 名前 (Name)
  Data Type: string
  Required: true
  Format: "姓 名" (Japanese name format)
  Example: "萬谷 彰通"
  Character Set: Unicode (Japanese characters supported)
  
Column Name: 年齢 (Age)
  Data Type: integer
  Required: false
  Range: 18-70 (typical range)
  Preprocessing: Convert to numeric, handle missing values
  Missing Value Handling: Convert to NaN
  
Column Name: 媒体のリンク (Media Link)
  Data Type: string (URL)
  Required: false
  Format: HTTP/HTTPS URL
  Purpose: Reference to job posting source
  
Column Name: 応募経路 (Application Channel)
  Data Type: categorical string
  Required: true
  Values: 
    - "ビズリーチ" (BizReach)
    - "ダイレクト" (Direct)
    - "リファラル" (Referral)
    - "その他" (Other)
  Preprocessing: Fill missing with "不明" (Unknown)
  
Column Name: 応募経路詳細 (Application Channel Details)
  Data Type: text
  Required: false
  Purpose: Detailed description of application source
  Character Limit: No specific limit
  
Column Name: スカウト (Scout)
  Data Type: categorical string
  Required: false
  Values:
    - "スカウト" (Scout)
    - "応募" (Direct Application)
    - null/empty
  Preprocessing: Fill missing with "不明"
  
Column Name: 選考ステップ (Selection Step)
  Data Type: categorical string
  Required: false
  Values:
    - "カジュアル面談" (Casual Interview)
    - "一次選考" (First Round)
    - "二次選考" (Second Round)
    - "三次選考" (Third Round)
    - "最終選考" (Final Round)
    - "内定" (Job Offer)
    - Other custom steps
  Preprocessing: Fill missing with "不明"
  
Column Name: 職種 (Job Position)
  Data Type: categorical string
  Required: true
  Format: "B-##_職種名" or custom format
  Examples:
    - "B-03_リードデザイナー（UI/UXデザイナー）"
    - "B-02_事業部VPoE候補"
  Purpose: Used for filtering and job position analysis
  
Column Name: 現所属 (Current Affiliation)
  Data Type: string
  Required: false
  Purpose: Current company/organization
  
Column Name: 最終学歴 (Final Education)
  Data Type: string
  Required: false
  Purpose: Educational background analysis
  
Column Name: 職歴 (Work History)
  Data Type: text
  Required: false
  Purpose: Career background information
  
Column Name: Email
  Data Type: string (email format)
  Required: false
  Validation: Email format validation
  Privacy: Handle as PII
  
Column Name: 電話番号 (Phone Number)
  Data Type: string
  Required: false
  Privacy: Handle as PII
  
Column Name: メモ (Memo)
  Data Type: text
  Required: false
  Purpose: Free-text notes about candidate
  Character Set: Unicode (Japanese text)
  
Column Name: 選考終了理由 (Selection End Reason)
  Data Type: categorical string
  Required: false
  Values:
    - "応募者辞退" (Candidate Withdrawal)
    - "会社都合" (Company Decision)
    - "内定" (Job Offer)
    - null/empty (Ongoing)
    
Column Name: 選考終了日時 (Selection End Time)
  Data Type: datetime
  Required: false
  Format: "YYYY/MM/DD HH:MM"
  Preprocessing: Convert to pandas datetime
  
Column Name: 詳細画面のリンク (Detail Screen Link)
  Data Type: string (URL)
  Required: false
  Format: HERP platform URL
  Purpose: Link back to original record
```

### Candidacy Data Preprocessing Rules

#### Date Processing
```python
def preprocess_candidacy_dates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Date Columns: ['応募時刻', '選考終了日時']
    Processing:
    1. Convert to pandas datetime with error='coerce'
    2. Handle Japanese date formats
    3. Set invalid dates to NaT (Not a Time)
    4. Validate date ranges (reasonable application dates)
    """
```

#### Categorical Processing
```python
def preprocess_candidacy_categories(df: pd.DataFrame) -> pd.DataFrame:
    """
    Categorical Columns: ['応募経路', '選考ステップ', '職種', 'スカウト']
    Processing:
    1. Fill NaN values with '不明' (Unknown)
    2. Convert to string type
    3. Standardize case and formatting
    4. Handle encoding issues
    """
```

#### Numeric Processing
```python
def preprocess_candidacy_numerics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Numeric Columns: ['年齢']
    Processing:
    1. Convert to numeric with error='coerce'
    2. Validate reasonable age ranges (18-70)
    3. Flag outliers for review
    """
```

## Evaluation Data Specifications

### File Information
```yaml
Default Filename: "herp_evaluation_results_at-2025-08-19 (2).csv"
Purpose: Interview evaluation results and feedback
Export Source: HERP evaluation system
```

### Schema Specification

#### Core Evaluation Schema
```yaml
Column Name: 応募ID (Application ID)
  Data Type: string (UUID format)
  Required: true
  Purpose: Foreign key to candidacy data
  Relationship: Many evaluations to one candidacy
  
Column Name: 応募者名 (Applicant Name)
  Data Type: string
  Required: true
  Format: May include ID numbers or Japanese names
  Example: "1811011152", "萬谷 彰通"
  
Column Name: 評価者名 (Evaluator Name)
  Data Type: string
  Required: true
  Format: "姓 名 [Organization]"
  Example: "新田 智啓 Datachain"
  Purpose: Identify interviewer for analysis
  
Column Name: 投稿日時 (Posted Date Time)
  Data Type: datetime
  Required: true
  Format: "YYYY/MM/DD HH:MM"
  Example: "2025/07/09 15:42"
  Preprocessing: Convert to pandas datetime
  
Column Name: フォームID (Form ID)
  Data Type: string (UUID format)
  Required: true
  Purpose: Identify evaluation form template
  
Column Name: フォーム名 (Form Name)
  Data Type: categorical string
  Required: true
  Values:
    - "業務委託書類選考" (Contract Document Review)
    - "正社員本選考" (Full-time Main Selection)
    - "カジュアル面談" (Casual Interview)
    - Custom form names
    
Column Name: フォームリビジョンID (Form Revision ID)
  Data Type: string (UUID format)
  Required: true
  Purpose: Track form version changes
  
Column Name: 項目番号 (Item Number)
  Data Type: integer
  Required: true
  Purpose: Order of evaluation questions
  Range: 0-N (sequential)
  
Column Name: 項目名 (Item Name)
  Data Type: categorical string
  Required: true
  Examples:
    - "評価ランク" (Evaluation Rank)
    - "評価補足" (Evaluation Details)
    - "申し送り事項" (Handover Notes)
    - "総合評価" (Overall Evaluation)
    
Column Name: 項目説明 (Item Description)
  Data Type: text
  Required: false
  Purpose: Question or instruction text
  Language: Japanese
  
Column Name: 項目種別 (Item Type)
  Data Type: categorical string
  Required: true
  Values:
    - "単一選択式" (Single Choice)
    - "自由記述" (Free Text)
    - "複数選択式" (Multiple Choice)
    
Column Name: 回答 (Response)
  Data Type: text
  Required: false (may be empty)
  Content: Evaluation response/feedback
  Language: Primarily Japanese
  Purpose: Primary analysis content for keyword analysis
```

### Evaluation Response Patterns

#### Evaluation Rank Values
```yaml
Single Choice Responses (評価ランク):
  - "S: 優秀（是非採用したい）" (Excellent - Highly Recommended)
  - "A: 合格（採用基準を満たしている）" (Pass - Meets Standards)  
  - "B: 不合格（合格基準を満たしていない）" (Fail - Does Not Meet Standards)
  - "C: 判断保留（追加情報が必要）" (Hold - Additional Info Needed)
  
Binary Classification:
  - Pass: S, A grades
  - Fail: B, C grades
```

#### Free Text Response Categories
```yaml
評価補足 (Evaluation Details):
  Purpose: Detailed feedback for recruiting team
  Content: Technical assessment, concerns, recommendations
  Length: Variable (typically 50-500 characters)
  
申し送り事項 (Handover Notes):
  Purpose: Information for next interviewer
  Content: Questions to ask, concerns, follow-up items
  May be empty: Common to have no handover notes
  
総合評価 (Overall Evaluation):
  Purpose: Comprehensive evaluation summary
  Content: Structured feedback with numbered sections
  Format: Often includes ratings, strengths, concerns
```

### Evaluation Data Preprocessing Rules

#### Score Extraction
```python
def preprocess_evaluation_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Score Processing:
    1. Identify columns containing 'スコア' or '評価'
    2. Extract numeric values from text responses
    3. Handle grade mappings (S=4, A=3, B=2, C=1)
    4. Convert to numeric for statistical analysis
    """
```

#### Text Cleaning
```python
def preprocess_evaluation_text(df: pd.DataFrame) -> pd.DataFrame:
    """
    Text Response Processing:
    1. Normalize Japanese text encoding
    2. Remove HTML/markdown formatting
    3. Handle special characters and URLs
    4. Prepare for keyword analysis
    """
```

## Interviewer Data Specifications

### File Information
```yaml
Filename: "passed_by_sab_results.csv"
Purpose: Detailed interviewer responses for keyword analysis
Source: HERP interview feedback system
Content: Rich text responses from interviewers
```

### Schema Specification
```yaml
Schema: Similar to evaluation data with extended response content
Primary Difference: Richer text responses for keyword analysis
Purpose: Detailed Japanese text processing and interviewer behavior analysis
Response Length: Typically longer, more detailed feedback
```

### Keyword Analysis Requirements
```yaml
Japanese Text Processing Requirements:
  Morphological Analysis: Janome tokenizer
  Part-of-Speech Filtering: Nouns, verbs, adjectives
  Stop Word Removal: Japanese-specific stop words
  Minimum Token Length: >2 characters
  
TF-IDF Analysis:
  Purpose: Identify distinctive keywords per interviewer
  Vocabulary: Japanese terms and technical vocabulary
  Normalization: L2 normalization
  
Semantic Categorization:
  Technology: ML-based evaluation aspect detection
  Categories: Technical skills, soft skills, cultural fit, etc.
  Model: sentence-transformers for Japanese text
```

## Data Validation Rules

### Input Validation Specifications

#### File Validation
```yaml
File Size Limits:
  Maximum: 100MB per file (configurable)
  Minimum: 1KB (non-empty files)
  
File Format Validation:
  Allowed Extensions: ['.csv', '.xlsx', '.xls', '.numbers']
  Content Type Verification: Required
  Encoding: UTF-8 for CSV files
  
Header Validation:
  Required Columns: Application ID for all files
  Column Name Matching: Exact match for Japanese column names
  Empty Column Handling: Generate column_N names for unnamed columns
```

#### Data Type Validation
```python
def validate_candidacy_data(df: pd.DataFrame) -> List[str]:
    """
    Validation Rules:
    1. 応募ID: Must be valid UUID format
    2. 応募時刻: Must be parseable as datetime
    3. 年齢: If present, must be numeric and reasonable (0-100)
    4. Email: If present, must match email regex pattern
    5. 職種: Cannot be empty for job position analysis
    
    Returns: List of validation errors
    """

def validate_evaluation_data(df: pd.DataFrame) -> List[str]:
    """
    Validation Rules:
    1. 応募ID: Must be valid UUID format
    2. 評価者名: Cannot be empty
    3. 投稿日時: Must be parseable as datetime
    4. 項目種別: Must match known item types
    5. Foreign Key: Application ID should exist in candidacy data (warning)
    
    Returns: List of validation errors
    """
```

#### Business Logic Validation
```yaml
Cross-Reference Validation:
  Evaluation → Candidacy: Application IDs should match
  Handling: Log warnings for orphaned evaluations
  
Date Range Validation:
  Application Dates: Should be within reasonable business timeframe
  Evaluation Dates: Should be after or equal to application dates
  Future Dates: Flag as potential data entry errors
  
Categorical Value Validation:
  Job Positions: Should follow expected naming patterns
  Selection Steps: Should be logical progression
  Application Channels: Should match known sources
```

## Data Processing Pipeline

### Stage 1: Data Loading
```yaml
Process Flow:
1. File Detection:
   - Check default locations in priority order
   - Validate file existence and accessibility
   - Determine file format from extension

2. Format-Specific Loading:
   - CSV: Handle encoding and title row detection
   - Excel: Use openpyxl engine for reliability  
   - Numbers: Use numbers-parser library
   
3. Initial Validation:
   - Check for required columns
   - Validate basic data integrity
   - Report loading statistics
```

### Stage 2: Data Preprocessing
```yaml
Process Flow:
1. Data Type Conversion:
   - Date columns → pandas datetime
   - Numeric columns → numeric with error handling
   - Text columns → string with encoding normalization
   
2. Missing Value Handling:
   - Categorical: Fill with '不明' (Unknown)
   - Numeric: Leave as NaN for analysis
   - Text: Leave as empty string or NaN
   
3. Data Cleaning:
   - Remove leading/trailing whitespace
   - Standardize categorical values
   - Handle special characters and encoding issues
```

### Stage 3: Data Validation
```yaml
Process Flow:
1. Schema Validation:
   - Verify expected columns exist
   - Check data types after preprocessing
   - Validate required field constraints
   
2. Business Rule Validation:
   - Date range checks
   - Cross-reference validation
   - Categorical value validation
   
3. Quality Assessment:
   - Calculate missing value percentages
   - Identify potential data quality issues
   - Generate data quality report
```

### Stage 4: Analysis Preparation
```yaml
Process Flow:
1. Index Creation:
   - Set appropriate DataFrame indices
   - Optimize for analysis query patterns
   - Prepare for filtering operations
   
2. Cache Preparation:
   - Generate cache keys for keyword analysis
   - Check existing cache validity
   - Prepare for incremental updates
   
3. Memory Optimization:
   - Convert object columns to categories where appropriate
   - Optimize DataFrame memory usage
   - Prepare for concurrent access
```

## File Format Specifications

### CSV Format Specifications
```yaml
Encoding: UTF-8
Line Endings: \n (Unix) or \r\n (Windows)
Delimiter: Comma (,)
Quote Character: Double quote (")
Escape Character: Backslash (\)

Header Row Handling:
  Title Row Detection: Compare first and second lines
  Skip Logic: If first line has no commas but second does
  Column Names: Use exact Japanese column names
  
Special Character Handling:
  Japanese Characters: Full Unicode support
  Embedded Commas: Properly quoted
  Embedded Newlines: Supported within quotes
  URLs: Preserved as-is
```

### Excel Format Specifications
```yaml
Supported Versions:
  - Excel 2007+ (.xlsx, .xlsm)
  - Excel 97-2003 (.xls)
  
Reading Configuration:
  Engine: openpyxl (for .xlsx files)
  Sheet Selection: First sheet by default
  Header Row: Row 1 (index 0)
  
Limitations:
  Formulas: Evaluated values only
  Formatting: Lost during import
  Charts/Images: Ignored
  Multiple Sheets: Only first sheet processed
```

### Apple Numbers Format Specifications
```yaml
Library: numbers-parser
Version Support: Numbers 5.0+
Processing:
  Document Structure: First sheet, first table
  Header Generation: From first row
  Empty Cells: Converted to NaN
  Data Types: Auto-detected by pandas
  
Limitations:
  Optional Dependency: Graceful fallback if not installed
  Performance: Slower than CSV/Excel processing
  Complex Layouts: Simple tables only
```

## Data Quality Requirements

### Completeness Requirements
```yaml
Critical Fields (Must Not Be Empty):
  Candidacy: 応募ID, 応募時刻, 名前, 職種
  Evaluation: 応募ID, 評価者名, 投稿日時, 項目名, 項目種別
  
Acceptable Missing Data:
  Candidacy: 年齢, 現所属, 最終学歴, 職歴
  Evaluation: 回答 (may be empty for some question types)
  
Missing Data Thresholds:
  Warning Level: >20% missing in optional fields
  Error Level: >5% missing in critical fields
```

### Consistency Requirements
```yaml
UUID Format Consistency:
  Pattern: 8-4-4-4-12 hexadecimal format
  Case: Lowercase preferred
  Validation: Full UUID v4 format checking
  
Date Format Consistency:
  Input: "YYYY/MM/DD HH:MM" or "YYYY-MM-DD HH:MM"
  Storage: pandas datetime objects
  Timezone: JST (Japan Standard Time) assumed
  
Japanese Text Consistency:
  Encoding: UTF-8 throughout pipeline
  Character Normalization: NFKC form
  Mixed Scripts: Support for hiragana, katakana, kanji, romaji
```

### Accuracy Requirements
```yaml
Data Range Validation:
  Age: 0-100 years (with warnings for extremes)
  Dates: 2020-present (business context appropriate)
  
Cross-Reference Accuracy:
  Foreign Keys: 95%+ match rate between datasets
  Evaluator Names: Consistent spelling across records
  Job Positions: Standardized naming conventions
```

## Error Handling Specifications

### Error Classification
```yaml
Critical Errors (Stop Processing):
  - File not found or unreadable
  - Completely malformed data structure
  - Missing all required columns
  - Encoding errors that prevent parsing
  
Warning Errors (Continue with Logging):
  - Missing optional columns
  - Some invalid dates or numeric values
  - Foreign key mismatches
  - Data quality issues below threshold
  
Information Messages:
  - Successful data loading statistics
  - Preprocessing transformation counts
  - Cache hit/miss information
```

### Error Recovery Strategies
```yaml
Invalid Data Handling:
  Date Parsing: Convert unparseable dates to NaT
  Numeric Conversion: Convert invalid numbers to NaN
  Text Encoding: Replace invalid characters with placeholders
  
Missing Column Handling:
  Optional Columns: Create with default values
  Required Columns: Raise critical error
  Renamed Columns: Attempt fuzzy matching
  
File Format Issues:
  Title Rows: Auto-detect and skip
  Extra Columns: Include with generated names
  Short Rows: Pad with NaN values
```

### Logging Specifications
```yaml
Log Levels:
  ERROR: Critical failures requiring intervention
  WARNING: Data quality issues requiring attention
  INFO: Normal processing information
  DEBUG: Detailed processing steps
  
Log Content:
  Data Loading: File paths, record counts, processing time
  Validation: Error counts, warning summaries
  Preprocessing: Transformation statistics
  
Log Format:
  Timestamp: ISO 8601 format
  Component: Module and function name
  Message: Human-readable description
  Context: Relevant data (file names, record IDs)
```

## Cache Data Specifications

### Keyword Analysis Cache
```yaml
Cache Location: cache/keyword_analysis/
File Format: JSON
Naming Convention: keyword_analysis_{md5_hash}.json

Cache Key Generation:
  Input: DataFrame content + analysis parameters
  Algorithm: MD5 hash of serialized data
  Purpose: Detect data changes for invalidation
  
Cache Content Structure:
{
  "metadata": {
    "created_at": "ISO 8601 timestamp",
    "data_hash": "MD5 hash of source data",
    "analysis_version": "Keyword analyzer version",
    "record_count": "Number of processed records"
  },
  "interviewer_analysis": {
    "interviewer_name": {
      "keywords": ["keyword1", "keyword2", ...],
      "tfidf_scores": {"keyword": score, ...},
      "categorized_keywords": {
        "technical": [...],
        "soft_skills": [...],
        "cultural_fit": [...]
      },
      "evaluation_count": "Number of evaluations",
      "distinctive_keywords": [...]
    }
  },
  "comparison_data": {
    "global_keywords": [...],
    "interviewer_similarities": {...},
    "keyword_distributions": {...}
  },
  "summary": {
    "total_interviewers": "Number",
    "total_keywords": "Number",
    "analysis_time_ms": "Processing duration"
  }
}
```

### Cache Management
```yaml
Cache Invalidation:
  Trigger: Data hash change detection
  Process: Delete existing cache files for changed data
  Rebuild: Automatic on next analysis request
  
Cache Optimization:
  Size Limits: 100MB total cache directory size
  Cleanup: Remove oldest files when limit exceeded
  Compression: JSON with readable formatting (no compression)
  
Cache Performance:
  Hit Rate Target: >80% for repeated analysis
  Load Time: <1 second for cached results
  Storage Efficiency: <10MB per 1000 evaluation records
```

This completes the comprehensive DATA_SPECIFICATIONS.md document. The system's data requirements are now fully specified for reconstruction by another developer.