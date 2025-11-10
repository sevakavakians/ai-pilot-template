"""Tests for data loader module"""

from pathlib import Path

import pandas as pd
import pytest

from src.data import loader as loader_module
from src.data.loader import DEFAULT_CANDIDACY_FILENAMES, HERPDataLoader


class TestHERPDataLoader:
    """Test suite for HERPDataLoader"""
    
    @pytest.fixture
    def loader(self):
        """Create a loader instance"""
        return HERPDataLoader()
        
    def test_loader_initialization(self, loader):
        """Test loader initialization"""
        expected_dir = Path(loader_module.__file__).resolve().parent
        assert loader.data_dir == expected_dir
        
    def test_loader_with_custom_dir(self):
        """Test loader with custom directory"""
        custom_dir = Path("/custom/path")
        loader = HERPDataLoader(data_dir=custom_dir)
        assert loader.data_dir == custom_dir

    def test_load_candidacy_data_from_csv(self, tmp_path):
        """Ensure candidacy CSV files under src/data are loaded"""
        loader = HERPDataLoader(data_dir=tmp_path)
        csv_path = tmp_path / DEFAULT_CANDIDACY_FILENAMES[0]
        test_data = pd.DataFrame(
            {
                "応募時刻": ["2024-01-01"],
                "年齢": [30],
                "応募経路": ["エージェント"],
                "スカウト": ["はい"],
            }
        )
        test_data.to_csv(csv_path, index=False)
        
        df = loader.load_candidacy_data()
        
        # Check basic structure after preprocessing
        assert len(df) == 1
        assert "応募時刻" in df.columns
        assert "年齢" in df.columns
        assert pd.api.types.is_datetime64_any_dtype(df["応募時刻"])
        assert pd.api.types.is_numeric_dtype(df["年齢"])
        
    def test_load_candidacy_data_from_parent_dir(self, tmp_path):
        """CSV in src/ (parent of src/data) should be detected"""
        src_root = tmp_path / "src"
        data_dir = src_root / "data"
        data_dir.mkdir(parents=True)
        loader = HERPDataLoader(data_dir=data_dir)
        csv_path = src_root / DEFAULT_CANDIDACY_FILENAMES[0]
        test_data = pd.DataFrame({"応募時刻": ["2024-01-01"], "年齢": [30]})
        test_data.to_csv(csv_path, index=False)
        
        df = loader.load_candidacy_data()
        
        # Check basic structure after preprocessing
        assert len(df) == 1
        assert "応募時刻" in df.columns
        assert "年齢" in df.columns
        
    def test_numbers_dependency_optional(self, tmp_path, monkeypatch):
        """Skip Numbers files when numbers-parser is unavailable"""
        monkeypatch.setattr(loader_module, "Document", None)
        loader = HERPDataLoader(data_dir=tmp_path)
        numbers_file = tmp_path / DEFAULT_CANDIDACY_FILENAMES[1]
        numbers_file.write_text("placeholder", encoding="utf-8")
        
        with pytest.raises(FileNotFoundError):
            loader.load_candidacy_data()
        
    def test_preprocess_candidacy_data(self, loader):
        """Test candidacy data preprocessing"""
        test_data = pd.DataFrame({
            '応募時刻': ['2024-01-01', '2024-01-02'],
            '年齢': ['30', '25'],
            '応募経路': ['エージェント', None],
            'スカウト': ['はい', 'いいえ']
        })
        
        processed = loader._preprocess_candidacy_data(test_data)
        
        assert pd.api.types.is_datetime64_any_dtype(processed['応募時刻'])
        assert pd.api.types.is_numeric_dtype(processed['年齢'])
        assert processed['応募経路'].iloc[1] == '不明'
        
    def test_get_data_summary(self, loader):
        """Test data summary generation"""
        test_data = pd.DataFrame({
            'numeric_col': [1, 2, 3, 4, 5],
            'text_col': ['A', 'B', 'A', 'C', 'B']
        })
        
        summary = loader.get_data_summary(test_data)
        
        assert summary['total_records'] == 5
        assert 'numeric_col' in summary['columns']
        assert 'text_col' in summary['columns']
        assert 'numeric_col_stats' in summary
        assert 'text_col_distribution' in summary
