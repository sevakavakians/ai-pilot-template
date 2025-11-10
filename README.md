# HR Analysis System

A comprehensive HR analytics system for analyzing HERP candidacy and evaluation data. This system processes application data and evaluation metrics to provide insights into recruitment effectiveness, candidate patterns, and evaluation trends.

## Features

### Data Analysis
- **4,080+ candidacy records** with 19 data fields
- **10,184+ evaluation records** with 12 data fields
- **Multi-format support**: CSV, Excel, Apple Numbers files
- **Japanese text processing** for HR data

### Analytics Capabilities
- **Application channel analysis**: Track effectiveness of different recruitment sources
- **Candidate demographics**: Age, education, experience patterns
- **Timeline trends**: Application and evaluation patterns over time
- **Selection process flow**: Success rates across different stages
- **Evaluation scoring**: Statistical analysis of assessment results
- **Scout effectiveness**: Compare direct applications vs scouted candidates

## ⚠️ Data Privacy & Security

**CRITICAL**: This system processes personal and confidential HR data.

### 🔒 Security Requirements
- **NEVER commit data files** containing personal information to Git
- **Local processing only** - keep all HR data on secure local machines
- **Data anonymization** required for any shared examples or documentation
- **Compliance** with company privacy policies and relevant data protection regulations

### 📂 Data File Management
- Place data files in `data/` directory (automatically excluded from Git)
- Use anonymized samples in `data/sample/` for testing only
- See `data/README.md` for detailed data handling guidelines

## Quick Start

> **Python requirement**: Use Python 3.10–3.12 (tested on 3.11). pandas' current wheel toolchain fails to build on Python 3.13+, so install `python@3.11` via Homebrew or `pyenv` before running scripts.

```bash
# One-time setup
./init.sh

# Web Application (Recommended)
./run-webapp.sh              # Start web dashboard
make webapp                  # Alternative web start

# Command Line Interface
./run.sh summary             # Get data overview
./run.sh analyze-candidacies # Application data analysis
./run.sh analyze-evaluations # Evaluation data analysis
make analyze-all             # Run all analyses

# Development
make test                    # Run tests
make build                   # Build project
make notebook                # Start Jupyter
```

## Web Dashboard

### 🌐 **モダンなWebインターフェース**
- **アクセス**: http://localhost:8000 でダッシュボードにアクセス
- **ファイルアップロード**: ドラッグ&ドロップでCSV/Excel/Numbersファイルをアップロード
- **インタラクティブチャート**: Plotly.jsを使った動的な可視化
- **リアルタイム分析**: ファイルアップロード後、即座に分析結果を表示

### 📊 **ダッシュボード機能**
- 応募チャネル分布（円グラフ）
- 月別応募数推移（線グラフ）
- 年齢・学歴分布（棒グラフ）
- 詳細分析結果（JSON表示）

## Sample Output (CLI)

```
=== HR Data Summary ===

Candidacy Data:
  - Records: 4080
  - Columns: 19
  - Date Range: 2018-11-08 to 2025-08-19

Top Application Channels:
  - エージェント: 34.9%
  - ビズリーチ: 18.1%
  - LAPRAS: 13.5%
  - 求人媒体: 10.7%
  - 自社サイト: 5.9%
```

## Project Structure

- `src/` - Source code
  - `data/` - Data loading and processing
  - `analysis/` - Analysis modules for candidacy and evaluation data
  - `models/` - Data models and schemas
  - `visualization/` - Data visualization components
- `webapp/` - Web application
  - `backend/` - FastAPI server
  - `frontend/` - HTML/CSS/JavaScript dashboard
  - `static/` - Static files
- `tests/` - Test suites with pytest
- `reports/` - Generated analysis reports (JSON format)
- `notebooks/` - Jupyter notebooks for exploration
- `planning-docs/` - Project planning and tracking
- `docs/` - Comprehensive documentation

## Commands Reference

### Web Application Commands
```bash
./run-webapp.sh               # Start web dashboard (recommended)
make webapp                   # Alternative web start
make install-webapp           # Install web dependencies
```

### Analysis Commands
```bash
./run.sh summary              # Quick data overview
./run.sh analyze-candidacies  # Full candidacy analysis
./run.sh analyze-evaluations  # Full evaluation analysis
make analyze-all              # Run all analyses
```

### Development Commands
```bash
make install                  # Install dependencies
make test                     # Run test suite
make lint                     # Code quality checks
make format                   # Format code with black
make build                    # Build project
make clean                    # Remove generated files
```

### Generated Reports

Analysis results are saved as JSON files in `reports/`:
- `candidacy_analysis.json` - Application channel effectiveness, demographics, timelines
- `evaluation_analysis.json` - Score distributions, evaluator patterns, pass/fail rates

## Development with Claude Code

This project uses automated agents for development workflow:
- **project-manager**: Handles documentation updates and planning
- **test-analyst**: Manages testing and quality assurance

See `CLAUDE.md` for detailed development guidelines.

## License

[Your license here]
