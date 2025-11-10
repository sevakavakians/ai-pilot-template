"""Analysis module for HERP candidacy data"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CandidacyAnalyzer:
    """Analyze HERP candidacy data for insights"""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.results = {}
        
    def analyze_application_channels(self) -> Dict[str, Any]:
        """Analyze application channel distribution and effectiveness"""
        channel_stats = {}
        
        if '応募経路' in self.df.columns:
            channel_counts = self.df['応募経路'].value_counts()
            channel_pct = self.df['応募経路'].value_counts(normalize=True) * 100
            
            channel_stats['distribution'] = channel_counts.to_dict()
            channel_stats['percentage'] = channel_pct.round(1).to_dict()
            channel_stats['total_channels'] = len(channel_counts)
            
            if '選考ステップ' in self.df.columns:
                channel_conversion = self.df.groupby('応募経路').agg({
                    '選考ステップ': lambda x: (x != '不合格').mean() if '不合格' in x.values else 1.0
                }).round(3)
                channel_stats['conversion_rate'] = channel_conversion.to_dict()
                
        self.results['application_channels'] = channel_stats
        return channel_stats
        
    def analyze_scout_effectiveness(self) -> Dict[str, Any]:
        """Analyze scout vs direct application effectiveness"""
        scout_stats = {}
        
        if 'スカウト' in self.df.columns:
            scout_counts = self.df['スカウト'].value_counts()
            scout_stats['scout_applications'] = scout_counts.get('はい', 0)
            scout_stats['direct_applications'] = scout_counts.get('いいえ', 0)
            scout_stats['scout_ratio'] = round(
                scout_counts.get('はい', 0) / len(self.df) * 100, 1
            )
            
            if '選考ステップ' in self.df.columns:
                scout_df = self.df[self.df['スカウト'] == 'はい']
                direct_df = self.df[self.df['スカウト'] == 'いいえ']
                
                scout_stats['scout_pass_rate'] = self._calculate_pass_rate(scout_df)
                scout_stats['direct_pass_rate'] = self._calculate_pass_rate(direct_df)
                
        self.results['scout_effectiveness'] = scout_stats
        return scout_stats
        
    def analyze_job_positions(self) -> Dict[str, Any]:
        """Analyze application distribution by job positions"""
        position_stats = {}
        
        if '職種' in self.df.columns:
            position_counts = self.df['職種'].value_counts()
            position_stats['distribution'] = position_counts.head(20).to_dict()
            position_stats['total_positions'] = len(position_counts)
            position_stats['top_5_positions'] = position_counts.head(5).to_dict()
            
            if '選考ステップ' in self.df.columns:
                position_pass_rates = {}
                for position in position_counts.head(10).index:
                    pos_df = self.df[self.df['職種'] == position]
                    position_pass_rates[position] = self._calculate_pass_rate(pos_df)
                position_stats['pass_rates'] = position_pass_rates
                
        self.results['job_positions'] = position_stats
        return position_stats
        
    def analyze_timeline(self) -> Dict[str, Any]:
        """Analyze application timeline and trends"""
        timeline_stats = {}
        
        if '応募時刻' in self.df.columns:
            df_time = self.df.copy()
            df_time['応募時刻'] = pd.to_datetime(df_time['応募時刻'])
            
            df_time['year_month'] = df_time['応募時刻'].dt.to_period('M')
            monthly_counts = df_time.groupby('year_month').size()
            
            timeline_stats['monthly_applications'] = {
                str(k): v for k, v in monthly_counts.to_dict().items()
            }
            
            df_time['weekday'] = df_time['応募時刻'].dt.day_name()
            weekday_counts = df_time['weekday'].value_counts()
            timeline_stats['weekday_distribution'] = weekday_counts.to_dict()
            
            df_time['hour'] = df_time['応募時刻'].dt.hour
            hourly_counts = df_time.groupby('hour').size()
            timeline_stats['hourly_distribution'] = hourly_counts.to_dict()
            
            timeline_stats['date_range'] = {
                'start': str(df_time['応募時刻'].min()),
                'end': str(df_time['応募時刻'].max()),
                'total_days': (df_time['応募時刻'].max() - df_time['応募時刻'].min()).days
            }
            
        self.results['timeline'] = timeline_stats
        return timeline_stats
        
    def analyze_selection_process(self) -> Dict[str, Any]:
        """Analyze selection process steps and outcomes"""
        selection_stats = {}
        
        if '選考ステップ' in self.df.columns:
            step_counts = self.df['選考ステップ'].value_counts()
            selection_stats['step_distribution'] = step_counts.to_dict()
            
            if '選考終了理由' in self.df.columns:
                reason_counts = self.df['選考終了理由'].value_counts()
                selection_stats['rejection_reasons'] = reason_counts.head(15).to_dict()
                
                pass_reasons = ['内定承諾', '内定', '入社']
                fail_reasons = ['不合格', '辞退', 'お見送り']
                
                total_pass = sum(reason_counts.get(r, 0) for r in pass_reasons)
                total_fail = sum(reason_counts.get(r, 0) for r in fail_reasons)
                
                selection_stats['outcome_summary'] = {
                    'passed': total_pass,
                    'failed': total_fail,
                    'other': len(self.df) - total_pass - total_fail,
                    'pass_rate': round(total_pass / len(self.df) * 100, 2)
                }
                
        self.results['selection_process'] = selection_stats
        return selection_stats
        
    def analyze_demographics(self) -> Dict[str, Any]:
        """Analyze candidate demographics"""
        demo_stats = {}
        
        if '年齢' in self.df.columns:
            age_data = self.df['年齢'].dropna()
            demo_stats['age'] = {
                'mean': round(age_data.mean(), 1),
                'median': age_data.median(),
                'min': age_data.min(),
                'max': age_data.max(),
                'std': round(age_data.std(), 1)
            }
            
            age_bins = [20, 25, 30, 35, 40, 45, 50, 100]
            age_labels = ['20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50+']
            age_groups = pd.cut(age_data, bins=age_bins, labels=age_labels)
            demo_stats['age_groups'] = age_groups.value_counts().to_dict()
            
        if '最終学歴' in self.df.columns:
            education_counts = self.df['最終学歴'].value_counts()
            demo_stats['education'] = education_counts.head(10).to_dict()
            
        self.results['demographics'] = demo_stats
        return demo_stats
        
    def _calculate_pass_rate(self, df: pd.DataFrame) -> float:
        """Calculate pass rate for a given dataframe subset"""
        if '選考終了理由' in df.columns:
            pass_keywords = ['内定', '入社', '承諾']
            passed = df['選考終了理由'].fillna('').apply(
                lambda x: any(keyword in str(x) for keyword in pass_keywords)
            ).sum()
            return round(passed / len(df) * 100, 2) if len(df) > 0 else 0.0
        return 0.0
        
    def generate_full_report(self) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        logger.info("Generating full candidacy analysis report...")
        
        self.analyze_application_channels()
        self.analyze_scout_effectiveness()
        self.analyze_job_positions()
        self.analyze_timeline()
        self.analyze_selection_process()
        self.analyze_demographics()
        
        self.results['summary'] = {
            'total_applications': len(self.df),
            'analysis_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'data_columns': list(self.df.columns),
            'data_shape': self.df.shape
        }
        
        logger.info("Analysis report generated successfully")
        return self.results