"""Main entry point for HR Analysis System"""

import logging
import sys
from pathlib import Path
import click
import json

from src.data.loader import HERPDataLoader
from src.analysis.candidacy_analyzer import CandidacyAnalyzer
from src.analysis.evaluation_analyzer import EvaluationAnalyzer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
def cli():
    """HR Analysis System CLI"""
    pass


@cli.command()
@click.option('--data-dir', type=click.Path(exists=True), help='Data directory path')
@click.option('--output', type=click.Path(), default='reports/candidacy_analysis.json', 
              help='Output file path')
def analyze_candidacies(data_dir, output):
    """Analyze HERP candidacy data"""
    try:
        logger.info("Starting candidacy analysis...")
        
        loader = HERPDataLoader(Path(data_dir) if data_dir else None)
        df = loader.load_candidacy_data()
        
        logger.info(f"Loaded {len(df)} candidacy records")
        
        analyzer = CandidacyAnalyzer(df)
        results = analyzer.generate_full_report()
        
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
            
        logger.info(f"Analysis results saved to {output_path}")
        
        print("\n=== Candidacy Analysis Summary ===")
        print(f"Total Applications: {results['summary']['total_applications']}")
        
        if 'application_channels' in results:
            print("\nTop Application Channels:")
            channels = results['application_channels'].get('percentage', {})
            for channel, pct in list(channels.items())[:5]:
                print(f"  - {channel}: {pct}%")
                
        if 'scout_effectiveness' in results:
            scout = results['scout_effectiveness']
            print(f"\nScout Ratio: {scout.get('scout_ratio', 0)}%")
            
        print(f"\nDetailed results saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Error in candidacy analysis: {e}")
        sys.exit(1)


@cli.command()
@click.option('--data-dir', type=click.Path(exists=True), help='Data directory path')
@click.option('--output', type=click.Path(), default='reports/evaluation_analysis.json',
              help='Output file path')
def analyze_evaluations(data_dir, output):
    """Analyze HERP evaluation data"""
    try:
        logger.info("Starting evaluation analysis...")
        
        loader = HERPDataLoader(Path(data_dir) if data_dir else None)
        df = loader.load_evaluation_data()
        
        logger.info(f"Loaded {len(df)} evaluation records")
        
        analyzer = EvaluationAnalyzer(df)
        results = analyzer.generate_full_report()
        
        output_path = Path(output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)
            
        logger.info(f"Analysis results saved to {output_path}")
        
        print("\n=== Evaluation Analysis Summary ===")
        print(f"Total Evaluations: {results['summary']['total_evaluations']}")
        
        if 'pass_fail_patterns' in results and 'summary' in results['pass_fail_patterns']:
            summary = results['pass_fail_patterns']['summary']
            print(f"\nPass/Fail Summary:")
            print(f"  - Passed: {summary.get('passed', 0)}")
            print(f"  - Failed: {summary.get('failed', 0)}")
            print(f"  - Pass Rate: {summary.get('pass_rate', 0)}%")
            
        if 'score_distribution' in results and 'overall_statistics' in results['score_distribution']:
            overall = results['score_distribution']['overall_statistics']
            if overall:
                print(f"\nScore Statistics:")
                print(f"  - Mean Score: {overall.get('mean', 'N/A')}")
                print(f"  - Median Score: {overall.get('median', 'N/A')}")
                
        print(f"\nDetailed results saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Error in evaluation analysis: {e}")
        sys.exit(1)


@cli.command()
@click.option('--data-dir', type=click.Path(exists=True), help='Data directory path')
def summary(data_dir):
    """Get quick summary of available data"""
    try:
        loader = HERPDataLoader(Path(data_dir) if data_dir else None)
        
        print("\n=== HR Data Summary ===\n")
        
        try:
            candidacy_df = loader.load_candidacy_data()
            print(f"Candidacy Data:")
            print(f"  - Records: {len(candidacy_df)}")
            print(f"  - Columns: {len(candidacy_df.columns)}")
            print(f"  - Date Range: {candidacy_df['応募時刻'].min()} to {candidacy_df['応募時刻'].max()}")
        except Exception as e:
            print(f"  - Error loading candidacy data: {e}")
            
        try:
            eval_df = loader.load_evaluation_data()
            print(f"\nEvaluation Data:")
            print(f"  - Records: {len(eval_df)}")
            print(f"  - Columns: {len(eval_df.columns)}")
        except Exception as e:
            print(f"  - Error loading evaluation data: {e}")
            
    except Exception as e:
        logger.error(f"Error getting data summary: {e}")
        sys.exit(1)


if __name__ == '__main__':
    cli()