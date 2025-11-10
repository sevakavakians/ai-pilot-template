"""FastAPI backend for HR Analytics Web Application"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import json
import pandas as pd
from pathlib import Path
import tempfile
import logging
from typing import List, Dict, Any
import os
import sys

# Add project root to path to import our analysis modules
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.data.loader import HERPDataLoader
from src.analysis.candidacy_analyzer import CandidacyAnalyzer
from src.analysis.evaluation_analyzer import EvaluationAnalyzer
from src.analysis.keyword_analyzer import analyze_interviewer_keywords

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="HR Analytics API",
    description="API for HR candidacy and evaluation data analysis",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Global variables to store loaded data
candidacy_data = None
evaluation_data = None
candidacy_analysis = None
evaluation_analysis = None
interviewer_data = None


@app.get("/")
async def root():
    """Redirect to dashboard"""
    return RedirectResponse(url="/static/index.html")


@app.get("/api/health")
async def health_check():
    """Health check for API"""
    return {
        "status": "healthy",
        "candidacy_data_loaded": candidacy_data is not None,
        "evaluation_data_loaded": evaluation_data is not None
    }


@app.get("/api/job-positions")
async def get_job_positions():
    """Get available job positions from candidacy data"""
    try:
        loader = HERPDataLoader()
        positions = loader.get_job_positions()
        
        return {
            "success": True,
            "job_positions": ["全て"] + positions,
            "count": len(positions)
        }
    except Exception as e:
        logger.error(f"Error getting job positions: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get job positions: {str(e)}")


@app.post("/api/upload/candidacy")
async def upload_candidacy_file(file: UploadFile = File(...)):
    """Upload candidacy data file"""
    global candidacy_data, candidacy_analysis
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")
    
    # Check file extension
    allowed_extensions = ['.csv', '.xlsx', '.xls', '.numbers']
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Load data using our existing loader
        loader = HERPDataLoader()
        candidacy_data = loader.load_candidacy_data(tmp_file_path)
        
        # Run analysis
        analyzer = CandidacyAnalyzer(candidacy_data)
        candidacy_analysis = analyzer.generate_full_report()
        
        # Clean up temp file
        os.unlink(tmp_file_path)
        
        logger.info(f"Successfully loaded candidacy data: {len(candidacy_data)} records")
        
        return {
            "status": "success",
            "message": f"Candidacy data uploaded successfully",
            "records_count": len(candidacy_data),
            "columns": list(candidacy_data.columns)
        }
        
    except Exception as e:
        logger.error(f"Error processing candidacy file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.post("/api/upload/evaluation")
async def upload_evaluation_file(file: UploadFile = File(...)):
    """Upload evaluation data file"""
    global evaluation_data, evaluation_analysis
    
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected")
    
    # Check file extension
    allowed_extensions = ['.csv', '.xlsx', '.xls', '.numbers']
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        # Load data using our existing loader
        loader = HERPDataLoader()
        evaluation_data = loader.load_evaluation_data(tmp_file_path)
        
        # Run analysis
        analyzer = EvaluationAnalyzer(evaluation_data)
        evaluation_analysis = analyzer.generate_full_report()
        
        # Clean up temp file
        os.unlink(tmp_file_path)
        
        logger.info(f"Successfully loaded evaluation data: {len(evaluation_data)} records")
        
        return {
            "status": "success",
            "message": f"Evaluation data uploaded successfully",
            "records_count": len(evaluation_data),
            "columns": list(evaluation_data.columns)
        }
        
    except Exception as e:
        logger.error(f"Error processing evaluation file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@app.get("/api/analysis/candidacy")
async def get_candidacy_analysis(job_positions: str = None):
    """Get candidacy analysis results with optional job positions filtering"""
    try:
        loader = HERPDataLoader()
        
        # Parse job positions from comma-separated string
        if job_positions and job_positions != "全て":
            job_positions_list = [pos.strip() for pos in job_positions.split(',') if pos.strip()]
            filtered_data = loader.filter_candidacy_by_job_position(job_positions_list)
            logger.info(f"Analyzing candidacy data for job positions: {job_positions_list} ({len(filtered_data)} records)")
            filter_display = f"{len(job_positions_list)}個の職種"
        else:
            filtered_data = loader.load_candidacy_data()
            logger.info(f"Analyzing all candidacy data ({len(filtered_data)} records)")
            filter_display = "全て"
        
        if filtered_data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for job positions: {job_positions}")
        
        # Perform analysis on filtered data
        analyzer = CandidacyAnalyzer(filtered_data)
        analysis_result = analyzer.generate_full_report()
        
        # Add filter metadata
        analysis_result['filter'] = {
            'job_positions': job_positions or "全て",
            'filter_display': filter_display,
            'filtered_records': len(filtered_data)
        }
        
        return analysis_result
        
    except Exception as e:
        logger.error(f"Error in candidacy analysis: {str(e)}")
        # Fallback to cached analysis if available
        if candidacy_analysis is not None and not job_positions:
            return candidacy_analysis
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.get("/api/analysis/evaluation")
async def get_evaluation_analysis():
    """Get evaluation analysis results"""
    if evaluation_analysis is None:
        raise HTTPException(status_code=404, detail="No evaluation analysis available. Please upload data first.")
    
    return evaluation_analysis


@app.get("/api/data/candidacy/summary")
async def get_candidacy_summary():
    """Get candidacy data summary"""
    if candidacy_data is None:
        raise HTTPException(status_code=404, detail="No candidacy data loaded")
    
    return {
        "total_records": len(candidacy_data),
        "columns": list(candidacy_data.columns),
        "date_range": {
            "start": str(candidacy_data['応募時刻'].min()) if '応募時刻' in candidacy_data.columns else None,
            "end": str(candidacy_data['応募時刻'].max()) if '応募時刻' in candidacy_data.columns else None
        }
    }


@app.get("/api/data/evaluation/summary")
async def get_evaluation_summary():
    """Get evaluation data summary"""
    if evaluation_data is None:
        raise HTTPException(status_code=404, detail="No evaluation data loaded")
    
    return {
        "total_records": len(evaluation_data),
        "columns": list(evaluation_data.columns)
    }


@app.get("/api/charts/application-channels")
async def get_application_channels_chart(job_positions: str = None):
    """Get application channels chart data with optional job positions filtering"""
    try:
        loader = HERPDataLoader()
        
        # Parse job positions from comma-separated string and get filtered data
        if job_positions and job_positions != "全て":
            job_positions_list = [pos.strip() for pos in job_positions.split(',') if pos.strip()]
            filtered_data = loader.filter_candidacy_by_job_position(job_positions_list)
            title_suffix = f" ({len(job_positions_list)}個の職種)"
        else:
            filtered_data = loader.load_candidacy_data()
            title_suffix = ""
        
        if filtered_data.empty:
            raise HTTPException(status_code=404, detail="No data available")
        
        # Perform analysis on filtered data
        analyzer = CandidacyAnalyzer(filtered_data)
        channels_analysis = analyzer.analyze_application_channels()
        
        if 'percentage' not in channels_analysis:
            raise HTTPException(status_code=404, detail="No application channels data available")
        
        # Format data for chart library
        chart_data = [
            {"name": channel, "value": percentage}
            for channel, percentage in channels_analysis['percentage'].items()
        ]
        
        return {
            "type": "pie",
            "data": chart_data,
            "title": f"応募チャネル分布{title_suffix}"
        }
        
    except Exception as e:
        logger.error(f"Error generating application channels chart: {str(e)}")
        # Fallback to cached analysis if available
        if candidacy_analysis is not None and not job_position and 'application_channels' in candidacy_analysis:
            channels = candidacy_analysis['application_channels']
            if 'percentage' in channels:
                chart_data = [
                    {"name": channel, "value": percentage}
                    for channel, percentage in channels['percentage'].items()
                ]
                return {
                    "type": "pie",
                    "data": chart_data,
                    "title": "応募チャネル分布"
                }
        raise HTTPException(status_code=500, detail="Chart generation failed")


@app.get("/api/charts/timeline")
async def get_timeline_chart(job_positions: str = None):
    """Get timeline chart data with optional job positions filtering"""
    try:
        loader = HERPDataLoader()
        
        # Parse job positions from comma-separated string and get filtered data
        if job_positions and job_positions != "全て":
            job_positions_list = [pos.strip() for pos in job_positions.split(',') if pos.strip()]
            filtered_data = loader.filter_candidacy_by_job_position(job_positions_list)
            title_suffix = f" ({len(job_positions_list)}個の職種)"
        else:
            filtered_data = loader.load_candidacy_data()
            title_suffix = ""
        
        if filtered_data.empty:
            raise HTTPException(status_code=404, detail="No data available")
        
        # Perform analysis on filtered data
        analyzer = CandidacyAnalyzer(filtered_data)
        timeline_analysis = analyzer.analyze_timeline()
        
        if 'monthly_applications' not in timeline_analysis:
            raise HTTPException(status_code=404, detail="No timeline data available")
        
        # Format data for chart library
        chart_data = [
            {"month": month, "applications": count}
            for month, count in timeline_analysis['monthly_applications'].items()
        ]
        
        return {
            "type": "line",
            "data": chart_data,
            "title": f"月別応募数推移{title_suffix}"
        }
        
    except Exception as e:
        logger.error(f"Error generating timeline chart: {str(e)}")
        # Fallback to cached analysis if available
        if candidacy_analysis is not None and not job_positions and 'timeline' in candidacy_analysis:
            timeline = candidacy_analysis['timeline']
            if 'monthly_applications' in timeline:
                chart_data = [
                    {"month": month, "applications": count}
                    for month, count in timeline['monthly_applications'].items()
                ]
                return {
                    "type": "line",
                    "data": chart_data,
                    "title": "月別応募数推移"
                }
        raise HTTPException(status_code=500, detail="Chart generation failed")


@app.post("/api/auto-load-data")
async def auto_load_existing_data():
    """Auto-load existing data files from src directory"""
    global candidacy_data, evaluation_data, candidacy_analysis, evaluation_analysis, interviewer_data
    
    candidacy_loaded = False
    evaluation_loaded = False
    interviewer_loaded = False
    
    try:
        loader = HERPDataLoader()
        
        # Try to load candidacy data
        try:
            candidacy_data = loader.load_candidacy_data()
            analyzer = CandidacyAnalyzer(candidacy_data)
            candidacy_analysis = analyzer.generate_full_report()
            candidacy_loaded = True
            logger.info(f"Auto-loaded candidacy data: {len(candidacy_data)} records")
        except Exception as e:
            logger.info(f"Candidacy data not found or failed to load: {e}")
            
        # Try to load evaluation data
        try:
            evaluation_data = loader.load_evaluation_data()
            analyzer = EvaluationAnalyzer(evaluation_data)
            evaluation_analysis = analyzer.generate_full_report()
            evaluation_loaded = True
            logger.info(f"Auto-loaded evaluation data: {len(evaluation_data)} records")
        except Exception as e:
            logger.info(f"Evaluation data not found or failed to load: {e}")
            
        # Try to load interviewer data
        try:
            data_path = project_root / "data" / "passed_by_sab_results.csv"
            if data_path.exists():
                interviewer_data = pd.read_csv(data_path)
                interviewer_loaded = True
                logger.info(f"Auto-loaded interviewer data: {len(interviewer_data)} records")
        except Exception as e:
            logger.info(f"Interviewer data not found or failed to load: {e}")
            
        return {
            "status": "success",
            "candidacy_loaded": candidacy_loaded,
            "evaluation_loaded": evaluation_loaded,
            "interviewer_loaded": interviewer_loaded,
            "candidacy_records": len(candidacy_data) if candidacy_loaded else 0,
            "evaluation_records": len(evaluation_data) if evaluation_loaded else 0,
            "interviewer_records": len(interviewer_data) if interviewer_loaded else 0
        }
        
    except Exception as e:
        logger.error(f"Error in auto-load: {str(e)}")
        return {
            "status": "partial_success",
            "candidacy_loaded": candidacy_loaded,
            "evaluation_loaded": evaluation_loaded,
            "interviewer_loaded": interviewer_loaded,
            "candidacy_records": len(candidacy_data) if candidacy_loaded else 0,
            "evaluation_records": len(evaluation_data) if evaluation_loaded else 0,
            "interviewer_records": len(interviewer_data) if interviewer_loaded else 0
        }


@app.get("/api/charts/demographics")
async def get_demographics_chart(job_positions: str = None):
    """Get demographics chart data with optional job positions filtering"""
    try:
        loader = HERPDataLoader()
        
        # Parse job positions from comma-separated string and get filtered data
        if job_positions and job_positions != "全て":
            job_positions_list = [pos.strip() for pos in job_positions.split(',') if pos.strip()]
            filtered_data = loader.filter_candidacy_by_job_position(job_positions_list)
            title_suffix = f' ({len(job_positions_list)}個の職種)'
        else:
            filtered_data = loader.load_candidacy_data()
            title_suffix = ''
        
        if filtered_data.empty:
            raise HTTPException(status_code=404, detail="No data available")
        
        # Perform analysis on filtered data
        analyzer = CandidacyAnalyzer(filtered_data)
        demographics_analysis = analyzer.analyze_demographics()
        
        charts = {}
        
        # Age distribution
        if 'age_groups' in demographics_analysis:
            charts['age_distribution'] = {
                "type": "bar",
                "data": [
                    {"group": group, "count": count}
                    for group, count in demographics_analysis['age_groups'].items()
                ],
                "title": f"年齢分布{title_suffix}"
            }
        
        # Education distribution
        if 'education' in demographics_analysis:
            # Take top 10 education entries
            education_data = list(demographics_analysis['education'].items())[:10]
            charts['education_distribution'] = {
                "type": "horizontal_bar",
                "data": [
                    {"education": edu, "count": count}
                    for edu, count in education_data
                ],
                "title": f"学歴分布（Top 10）{title_suffix}"
            }
        
        return charts
        
    except Exception as e:
        logger.error(f"Error generating demographics chart: {str(e)}")
        # Fallback to cached analysis if available
        if candidacy_analysis is not None and not job_positions and 'demographics' in candidacy_analysis:
            demographics = candidacy_analysis['demographics']
            charts = {}
            
            # Age distribution
            if 'age_groups' in demographics:
                charts['age_distribution'] = {
                    "type": "bar",
                    "data": [
                        {"group": group, "count": count}
                        for group, count in demographics['age_groups'].items()
                    ],
                    "title": "年齢分布"
                }
            
            # Education distribution
            if 'education' in demographics:
                education_data = list(demographics['education'].items())[:10]
                charts['education_distribution'] = {
                    "type": "horizontal_bar",
                    "data": [
                        {"education": edu, "count": count}
                        for edu, count in education_data
                    ],
                    "title": "学歴分布（Top 10）"
                }
            
            return charts
        raise HTTPException(status_code=500, detail="Chart generation failed")


@app.post("/api/load-interviewer-data")
async def load_interviewer_data():
    """Load interviewer evaluation data from CSV"""
    global interviewer_data
    
    try:
        data_path = project_root / "data" / "passed_by_sab_results.csv"
        if not data_path.exists():
            raise HTTPException(status_code=404, detail="Interviewer data file not found")
        
        interviewer_data = pd.read_csv(data_path)
        logger.info(f"Successfully loaded interviewer data: {len(interviewer_data)} records")
        
        return {
            "success": True,
            "message": "Interviewer data loaded successfully",
            "data": interviewer_data.to_dict('records'),
            "summary": {
                "total_interviewers": interviewer_data['評価者名'].nunique(),
                "total_responses": len(interviewer_data),
                "total_candidates": interviewer_data['応募者名'].nunique()
            }
        }
        
    except Exception as e:
        logger.error(f"Error loading interviewer data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error loading data: {str(e)}")


@app.get("/api/interviewers")
async def get_interviewers():
    """Get list of all interviewers"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    evaluator_stats = interviewer_data['評価者名'].value_counts().to_dict()
    
    return {
        "interviewers": [
            {
                "name": name,
                "evaluation_count": count
            }
            for name, count in evaluator_stats.items()
        ],
        "total_evaluators": len(evaluator_stats)
    }


@app.get("/api/interviewer/{interviewer_name}")
async def get_interviewer_evaluations(interviewer_name: str):
    """Get all evaluations by a specific interviewer"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    # Filter data for the specific interviewer
    interviewer_evaluations = interviewer_data[
        interviewer_data['評価者名'] == interviewer_name
    ].copy()
    
    if interviewer_evaluations.empty:
        raise HTTPException(status_code=404, detail=f"No evaluations found for interviewer: {interviewer_name}")
    
    # Group by candidate and question type
    evaluations = []
    for _, row in interviewer_evaluations.iterrows():
        evaluations.append({
            "candidate_id": row['応募ID'],
            "candidate_name": row['応募者名'],
            "evaluation_date": row['投稿日時'],
            "form_name": row['フォーム名'],
            "question_type": row['項目名'],
            "question_description": row['項目説明'],
            "response": row['回答']
        })
    
    return {
        "interviewer": interviewer_name,
        "total_evaluations": len(evaluations),
        "evaluations": evaluations
    }


@app.get("/api/interviewer-analytics")
async def get_interviewer_analytics():
    """Get analytics about all interviewers"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    # Basic stats
    total_evaluations = len(interviewer_data)
    total_candidates = interviewer_data['応募ID'].nunique()
    total_interviewers = interviewer_data['評価者名'].nunique()
    
    # Evaluation distribution by interviewer
    evaluator_counts = interviewer_data['評価者名'].value_counts()
    
    # Question type distribution
    question_types = interviewer_data['項目名'].value_counts()
    
    # Time series data (if date column exists and is properly formatted)
    try:
        interviewer_data['date'] = pd.to_datetime(interviewer_data['投稿日時'])
        monthly_evaluations = interviewer_data.groupby(
            interviewer_data['date'].dt.to_period('M')
        ).size().to_dict()
        monthly_evaluations = {str(k): v for k, v in monthly_evaluations.items()}
    except:
        monthly_evaluations = {}
    
    return {
        "summary": {
            "total_evaluations": total_evaluations,
            "total_candidates": total_candidates,
            "total_interviewers": total_interviewers
        },
        "evaluator_distribution": evaluator_counts.to_dict(),
        "question_types": question_types.to_dict(),
        "monthly_evaluations": monthly_evaluations
    }


# Keyword Analysis Endpoints

@app.post("/api/analysis/keywords")
async def analyze_keywords():
    """Analyze keywords for all interviewers using cache"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    try:
        logger.info("Starting keyword analysis with caching...")
        analysis_result = analyze_interviewer_keywords(interviewer_data, use_cache=True)
        logger.info("Keyword analysis completed successfully")
        
        return {
            "success": True,
            "data": analysis_result,
            "message": "Keyword analysis completed (cached result may be used)"
        }
        
    except Exception as e:
        logger.error(f"Error in keyword analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Keyword analysis failed: {str(e)}")

@app.post("/api/analysis/keywords/precompute")
async def precompute_keyword_analysis():
    """Precompute and cache keyword analysis for all interviewers"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    try:
        logger.info("Precomputing keyword analysis for all interviewers...")
        
        # Force regeneration of analysis (ignore existing cache)
        analysis_result = analyze_interviewer_keywords(interviewer_data, use_cache=False)
        
        # Count how many interviewers were analyzed
        num_interviewers = len(analysis_result.get("interviewer_analysis", {}))
        
        return {
            "success": True,
            "message": f"Keyword analysis precomputed for {num_interviewers} interviewers",
            "interviewers_analyzed": num_interviewers
        }
        
    except Exception as e:
        logger.error(f"Error in keyword precomputation: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Keyword precomputation failed: {str(e)}")


@app.get("/api/analysis/keywords/{interviewer_name}")
async def get_interviewer_keywords(interviewer_name: str):
    """Get keyword analysis for a specific interviewer"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    try:
        # Filter data for specific interviewer
        interviewer_responses = interviewer_data[
            interviewer_data['評価者名'] == interviewer_name
        ].copy()
        
        if interviewer_responses.empty:
            raise HTTPException(status_code=404, detail=f"No data found for interviewer: {interviewer_name}")
        
        # Analyze keywords for this specific interviewer (use cache)
        analysis_result = analyze_interviewer_keywords(interviewer_responses, use_cache=True)
        
        return {
            "success": True,
            "interviewer": interviewer_name,
            "data": analysis_result['interviewer_analysis'].get(interviewer_name, {})
        }
        
    except Exception as e:
        logger.error(f"Error analyzing keywords for {interviewer_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Keyword analysis failed: {str(e)}")


@app.get("/api/analysis/keywords/wordcloud/{interviewer_name}")
async def get_interviewer_wordcloud(interviewer_name: str):
    """Get word cloud data for a specific interviewer"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    try:
        # Filter data for specific interviewer
        interviewer_responses = interviewer_data[
            interviewer_data['評価者名'] == interviewer_name
        ].copy()
        
        if interviewer_responses.empty:
            raise HTTPException(status_code=404, detail=f"No data found for interviewer: {interviewer_name}")
        
        # Analyze keywords and generate word cloud data
        from src.analysis.keyword_analyzer import KeywordAnalyzer
        analyzer = KeywordAnalyzer()
        
        # Combine all responses for this interviewer
        all_responses = ' '.join(interviewer_responses['回答'].dropna().astype(str))
        keywords = analyzer.preprocess_text(all_responses)
        
        from collections import Counter
        keyword_counts = Counter(keywords)
        top_keywords = keyword_counts.most_common(50)
        
        # Format for frontend visualization
        wordcloud_data = [
            {"text": word, "value": count} 
            for word, count in top_keywords
        ]
        
        return {
            "success": True,
            "interviewer": interviewer_name,
            "wordcloud_data": wordcloud_data
        }
        
    except Exception as e:
        logger.error(f"Error generating word cloud for {interviewer_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Word cloud generation failed: {str(e)}")


@app.get("/api/analysis/keywords/comparison")
async def get_keyword_comparison():
    """Get keyword comparison data across all interviewers"""
    if interviewer_data is None:
        raise HTTPException(status_code=404, detail="No interviewer data loaded")
    
    try:
        logger.info("Generating keyword comparison analysis...")
        analysis_result = analyze_interviewer_keywords(interviewer_data, use_cache=True)
        
        return {
            "success": True,
            "comparison_data": analysis_result.get('comparison_data', {}),
            "summary": analysis_result.get('summary', {})
        }
        
    except Exception as e:
        logger.error(f"Error in keyword comparison: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Keyword comparison failed: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )