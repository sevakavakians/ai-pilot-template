"""
Keyword Analysis Module for Interviewer Response Analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from collections import Counter, defaultdict
import re
import logging
import json
import os
from datetime import datetime
import hashlib

try:
    from janome.tokenizer import Tokenizer
    JANOME_AVAILABLE = True
except ImportError:
    JANOME_AVAILABLE = False
    logging.warning("Janome not available, using basic text processing")

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    logging.warning("Sentence transformers not available, using dictionary-based categorization")

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)


class KeywordAnalyzer:
    """Analyze keywords and evaluation patterns from interviewer responses"""
    
    def __init__(self, cache_dir: str = "cache/keyword_analysis"):
        # Setup cache directory
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
        self.tokenizer = None
        if JANOME_AVAILABLE:
            self.tokenizer = Tokenizer()
        
        # Initialize sentence transformer model
        self.sentence_model = None
        self.embedding_available = SENTENCE_TRANSFORMERS_AVAILABLE
        if self.embedding_available:
            try:
                # Using multilingual model for Japanese support
                self.sentence_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
                logger.info("Loaded sentence transformer model for embedding-based analysis")
                self.embedding_available = True
            except Exception as e:
                logger.warning(f"Failed to load sentence transformer model: {e}")
                self.embedding_available = False
        
        # Common stop words for Japanese
        self.stop_words = {
            '思う', '思います', 'ます', 'です', 'ある', 'いる', 'する', 'した', 'して',
            'こと', 'ため', 'よう', 'という', 'など', 'また', 'とても', 'かなり',
            'もの', 'ところ', 'そう', 'ので', 'から', 'まで', 'について', 'により',
            'による', 'において', 'として', 'とし', 'での', 'での', 'には', 'では',
            '候補者', '応募者', '面接', '評価', '回答', '質問', '項目', '内容'
        }
        
        # Evaluation-related keywords (for dictionary-based fallback)
        self.evaluation_categories = {
            'technical': ['技術', '技術力', 'スキル', '専門', '知識', '経験', '実装', '開発', 'プログラミング', 'コーディング'],
            'communication': ['コミュニケーション', '説明', '伝える', '話す', '聞く', '対話', '議論', '発表'],
            'leadership': ['リーダーシップ', 'チームワーク', '協調', '統率', '指導', 'マネジメント', '調整'],
            'attitude': ['積極性', '意欲', '熱意', '向上心', '学習', '成長', 'やる気', '姿勢', '態度'],
            'problem_solving': ['問題解決', '課題', '解決', '分析', '論理', '思考', '判断', '対応', '改善'],
            'personality': ['人柄', '性格', '人間性', '誠実', '信頼', '責任感', '協調性']
        }
        
        # Category descriptions for embedding-based analysis
        self.category_descriptions = {
            'technical': '技術的スキル、専門知識、プログラミング能力、開発経験、技術的な問題解決能力',
            'communication': 'コミュニケーション能力、説明力、プレゼンテーション、対話スキル、情報伝達能力',
            'leadership': 'リーダーシップ、チームワーク、マネジメント能力、統率力、チーム協調性',
            'attitude': '積極性、学習意欲、向上心、モチベーション、仕事への取り組み姿勢',
            'problem_solving': '問題解決能力、論理的思考、分析力、課題対応能力、判断力',
            'personality': '人格、人間性、誠実性、信頼性、責任感、性格的特徴'
        }
    
    def preprocess_text(self, text: str) -> List[str]:
        """Preprocess text and extract meaningful words"""
        if not text or pd.isna(text):
            return []
        
        # Clean text
        text = re.sub(r'[^\w\s]', '', text)
        text = text.strip()
        
        if not self.tokenizer:
            # Basic word splitting if Janome is not available
            words = text.split()
        else:
            # Use Janome for Japanese text processing
            tokens = self.tokenizer.tokenize(text)
            words = []
            for token in tokens:
                # Extract only meaningful parts (nouns, verbs, adjectives)
                if token.part_of_speech.split(',')[0] in ['名詞', '動詞', '形容詞']:
                    word = token.surface
                    if len(word) > 1 and word not in self.stop_words:
                        words.append(word)
        
        return [word for word in words if len(word) > 1 and word not in self.stop_words]
    
    def _get_data_hash(self, data: pd.DataFrame) -> str:
        """Generate hash for data to detect changes"""
        # Create a hash based on data content and column names
        content_hash = hashlib.md5(
            (str(data.shape) + str(data.columns.tolist()) + 
             str(data['評価者名'].unique().tolist()) + 
             str(data['回答'].fillna('').astype(str).sum())).encode()
        ).hexdigest()
        return content_hash
    
    def _get_cache_path(self, data_hash: str) -> str:
        """Get cache file path for given data hash"""
        return os.path.join(self.cache_dir, f"keyword_analysis_{data_hash}.json")
    
    def _save_cache(self, analysis_result: Dict, data_hash: str):
        """Save analysis result to cache"""
        try:
            cache_path = self._get_cache_path(data_hash)
            cache_data = {
                'timestamp': datetime.now().isoformat(),
                'data_hash': data_hash,
                'analysis_method': 'embedding-based' if self.embedding_available and self.sentence_model else 'dictionary-based',
                'result': analysis_result
            }
            
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Analysis result cached to {cache_path}")
        except Exception as e:
            logger.warning(f"Failed to save cache: {e}")
    
    def _load_cache(self, data_hash: str) -> Optional[Dict]:
        """Load analysis result from cache"""
        try:
            cache_path = self._get_cache_path(data_hash)
            if not os.path.exists(cache_path):
                return None
            
            with open(cache_path, 'r', encoding='utf-8') as f:
                cache_data = json.load(f)
            
            # Check if cache is valid (within last 24 hours for safety)
            cache_time = datetime.fromisoformat(cache_data['timestamp'])
            if (datetime.now() - cache_time).days > 1:
                logger.info("Cache expired, will regenerate")
                return None
            
            logger.info(f"Loaded analysis from cache: {cache_path}")
            return cache_data['result']
            
        except Exception as e:
            logger.warning(f"Failed to load cache: {e}")
            return None
    
    def analyze_interviewer_keywords(self, data: pd.DataFrame, use_cache: bool = True) -> Dict:
        """Analyze keywords for each interviewer with caching support"""
        logger.info("Starting keyword analysis for interviewers...")
        
        if '評価者名' not in data.columns or '回答' not in data.columns:
            raise ValueError("Required columns not found in data")
        
        # Generate data hash for caching
        data_hash = self._get_data_hash(data)
        
        # Try to load from cache first
        if use_cache:
            cached_result = self._load_cache(data_hash)
            if cached_result is not None:
                logger.info("Returning cached analysis result")
                return cached_result
        
        logger.info("Generating new analysis (cache miss or disabled)")
        interviewer_analysis = {}
        
        # Group by interviewer
        for interviewer_name, group in data.groupby('評価者名'):
            logger.info(f"Analyzing keywords for interviewer: {interviewer_name}")
            
            # Combine all responses for this interviewer
            all_responses = ' '.join(group['回答'].dropna().astype(str))
            
            # Extract keywords
            keywords = self.preprocess_text(all_responses)
            
            # Count keyword frequency
            keyword_counts = Counter(keywords)
            top_keywords = keyword_counts.most_common(20)
            
            # Categorize keywords
            category_scores = self.categorize_keywords(keywords)
            
            # Calculate TF-IDF for this interviewer vs others
            tfidf_keywords = self.calculate_tfidf_for_interviewer(
                data, interviewer_name
            )
            
            interviewer_analysis[interviewer_name] = {
                'total_responses': len(group),
                'total_words': len(keywords),
                'unique_words': len(set(keywords)),
                'top_keywords': top_keywords,
                'category_scores': category_scores,
                'distinctive_keywords': tfidf_keywords,
                'evaluation_focus': self.determine_evaluation_focus(category_scores),
                'analysis_method': 'embedding-based' if self.embedding_available and self.sentence_model else 'dictionary-based'
            }
        
        analysis_result = {
            'interviewer_analysis': interviewer_analysis,
            'summary': self.generate_summary(interviewer_analysis),
            'comparison_data': self.generate_comparison_data(interviewer_analysis)
        }
        
        # Save result to cache
        if use_cache:
            self._save_cache(analysis_result, data_hash)
        
        return analysis_result
    
    def categorize_keywords(self, keywords: List[str]) -> Dict[str, float]:
        """Categorize keywords into evaluation dimensions using hybrid approach"""
        if self.embedding_available and self.sentence_model:
            return self.categorize_keywords_embedding(keywords)
        else:
            return self.categorize_keywords_dictionary(keywords)
    
    def categorize_keywords_embedding(self, keywords: List[str]) -> Dict[str, float]:
        """Categorize keywords using sentence embeddings"""
        category_scores = defaultdict(float)
        total_keywords = len(keywords)
        
        if total_keywords == 0:
            return dict(category_scores)
        
        try:
            # Get embeddings for category descriptions
            category_embeddings = {}
            for category, description in self.category_descriptions.items():
                category_embeddings[category] = self.sentence_model.encode(description)
            
            # Calculate similarity for each keyword
            for keyword in keywords:
                if len(keyword) < 2:  # Skip very short keywords
                    continue
                    
                keyword_embedding = self.sentence_model.encode(keyword)
                
                # Find best matching category
                best_category = None
                best_similarity = 0.0
                
                for category, cat_embedding in category_embeddings.items():
                    # Calculate cosine similarity
                    similarity = cosine_similarity(
                        keyword_embedding.reshape(1, -1), 
                        cat_embedding.reshape(1, -1)
                    )[0][0]
                    
                    if similarity > best_similarity and similarity > 0.3:  # Threshold for meaningful similarity
                        best_similarity = similarity
                        best_category = category
                
                # Add to category score weighted by similarity
                if best_category:
                    category_scores[best_category] += best_similarity
            
            # Normalize scores
            if total_keywords > 0:
                for category in category_scores:
                    category_scores[category] = category_scores[category] / total_keywords
                    
            # Fallback to dictionary method for categories with very low scores
            dict_scores = self.categorize_keywords_dictionary(keywords)
            for category, score in dict_scores.items():
                if category not in category_scores or category_scores[category] < 0.05:
                    category_scores[category] = max(category_scores.get(category, 0), score * 0.5)
            
            logger.info(f"Embedding-based categorization completed with {len(category_scores)} categories")
            return dict(category_scores)
            
        except Exception as e:
            logger.warning(f"Embedding-based categorization failed: {e}, falling back to dictionary method")
            return self.categorize_keywords_dictionary(keywords)
    
    def categorize_keywords_dictionary(self, keywords: List[str]) -> Dict[str, float]:
        """Categorize keywords using dictionary matching (fallback method)"""
        category_scores = defaultdict(int)
        total_keywords = len(keywords)
        
        if total_keywords == 0:
            return dict(category_scores)
        
        for keyword in keywords:
            for category, category_keywords in self.evaluation_categories.items():
                if any(cat_word in keyword for cat_word in category_keywords):
                    category_scores[category] += 1
        
        # Normalize scores
        for category in category_scores:
            category_scores[category] = category_scores[category] / total_keywords
        
        return dict(category_scores)
    
    def calculate_tfidf_for_interviewer(self, data: pd.DataFrame, interviewer_name: str) -> List[Tuple[str, float]]:
        """Calculate TF-IDF to find distinctive keywords for an interviewer"""
        try:
            # Prepare documents (one per interviewer)
            interviewer_docs = {}
            for name, group in data.groupby('評価者名'):
                all_responses = ' '.join(group['回答'].dropna().astype(str))
                processed_text = ' '.join(self.preprocess_text(all_responses))
                interviewer_docs[name] = processed_text
            
            if len(interviewer_docs) < 2:
                return []
            
            # Create TF-IDF vectorizer
            vectorizer = TfidfVectorizer(
                max_features=100,
                ngram_range=(1, 2),
                min_df=1,
                max_df=0.95
            )
            
            # Fit and transform
            docs = list(interviewer_docs.values())
            names = list(interviewer_docs.keys())
            
            tfidf_matrix = vectorizer.fit_transform(docs)
            feature_names = vectorizer.get_feature_names_out()
            
            # Get scores for target interviewer
            target_idx = names.index(interviewer_name)
            scores = tfidf_matrix[target_idx].toarray()[0]
            
            # Get top keywords with scores
            keyword_scores = list(zip(feature_names, scores))
            keyword_scores.sort(key=lambda x: x[1], reverse=True)
            
            # Return top 10 distinctive keywords
            return keyword_scores[:10]
            
        except Exception as e:
            logger.warning(f"TF-IDF calculation failed: {str(e)}")
            return []
    
    def determine_evaluation_focus(self, category_scores: Dict[str, float]) -> str:
        """Determine the main evaluation focus of an interviewer"""
        if not category_scores:
            return "general"
        
        max_category = max(category_scores.items(), key=lambda x: x[1])
        if max_category[1] > 0.1:  # Threshold for significant focus
            return max_category[0]
        return "balanced"
    
    def generate_summary(self, interviewer_analysis: Dict) -> Dict:
        """Generate summary statistics"""
        total_interviewers = len(interviewer_analysis)
        
        # Aggregate statistics
        total_responses = sum(data['total_responses'] for data in interviewer_analysis.values())
        avg_responses = total_responses / total_interviewers if total_interviewers > 0 else 0
        
        # Focus distribution
        focus_distribution = Counter(
            data['evaluation_focus'] for data in interviewer_analysis.values()
        )
        
        return {
            'total_interviewers': total_interviewers,
            'total_responses': total_responses,
            'avg_responses_per_interviewer': round(avg_responses, 1),
            'focus_distribution': dict(focus_distribution)
        }
    
    def generate_comparison_data(self, interviewer_analysis: Dict) -> Dict:
        """Generate data for interviewer comparison visualizations"""
        comparison_data = {
            'category_comparison': {},
            'keyword_overlap': {},
            'similarity_matrix': {}
        }
        
        # Category comparison matrix
        categories = list(self.evaluation_categories.keys())
        interviewers = list(interviewer_analysis.keys())
        
        category_matrix = []
        for interviewer in interviewers:
            scores = interviewer_analysis[interviewer]['category_scores']
            row = [scores.get(cat, 0) for cat in categories]
            category_matrix.append(row)
        
        comparison_data['category_comparison'] = {
            'interviewers': interviewers,
            'categories': categories,
            'scores': category_matrix
        }
        
        return comparison_data
    
    def generate_wordcloud_data(self, interviewer_name: str, interviewer_data: Dict) -> Dict:
        """Generate word cloud data for a specific interviewer"""
        top_keywords = interviewer_data.get('top_keywords', [])
        
        # Format for word cloud
        wordcloud_data = {
            'words': [{'text': word, 'value': count} for word, count in top_keywords[:50]]
        }
        
        return wordcloud_data


def analyze_interviewer_keywords(data: pd.DataFrame, use_cache: bool = True) -> Dict:
    """Main function to analyze interviewer keywords with caching"""
    analyzer = KeywordAnalyzer()
    return analyzer.analyze_interviewer_keywords(data, use_cache=use_cache)