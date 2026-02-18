"""Tests for coverage differ."""
import pytest
from src.coverage_diff.differ import CoverageDiffer


class TestCoverageDiffer:
    """Test CoverageDiffer class."""

    def test_calculate_diff_improved_coverage(self):
        """Test coverage improvement detection."""
        base_coverage = {
            "src/main.py": {
                "lines": {1: 1, 2: 0, 3: 1, 4: 0}
            }
        }
        head_coverage = {
            "src/main.py": {
                "lines": {1: 1, 2: 1, 3: 1, 4: 1}
            }
        }
        changed_files = {"src/main.py"}

        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        result = differ.calculate_diff()

        assert result["files"]["src/main.py"]["delta"] == 50.0
        assert result["files"]["src/main.py"]["base_coverage"] == 50.0
        assert result["files"]["src/main.py"]["head_coverage"] == 100.0
        assert result["files"]["src/main.py"]["gained_coverage"] == [2, 4]
        assert result["overall_delta"] == 50.0

    def test_calculate_diff_lost_coverage(self):
        """Test coverage regression detection."""
        base_coverage = {
            "src/main.py": {
                "lines": {1: 1, 2: 1, 3: 1, 4: 1}
            }
        }
        head_coverage = {
            "src/main.py": {
                "lines": {1: 1, 2: 0, 3: 1, 4: 0}
            }
        }
        changed_files = {"src/main.py"}

        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        result = differ.calculate_diff()

        assert result["files"]["src/main.py"]["delta"] == -50.0
        assert result["files"]["src/main.py"]["lost_coverage"] == [2, 4]
        assert result["overall_delta"] == -50.0

    def test_calculate_diff_only_changed_files(self):
        """Test that only changed files are included."""
        base_coverage = {
            "src/main.py": {"lines": {1: 1}},
            "src/other.py": {"lines": {1: 0}}
        }
        head_coverage = {
            "src/main.py": {"lines": {1: 0}},
            "src/other.py": {"lines": {1: 1}}
        }
        changed_files = {"src/main.py"}

        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        result = differ.calculate_diff()

        assert "src/main.py" in result["files"]
        assert "src/other.py" not in result["files"]

    def test_calculate_diff_new_file(self):
        """Test handling of newly added files."""
        base_coverage = {}
        head_coverage = {
            "src/new.py": {"lines": {1: 1, 2: 1}}
        }
        changed_files = {"src/new.py"}

        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        result = differ.calculate_diff()

        assert result["files"]["src/new.py"]["head_coverage"] == 100.0
        assert result["files"]["src/new.py"]["base_coverage"] == 0.0

    def test_summary_generation(self):
        """Test summary statistics generation."""
        base_coverage = {
            "improved.py": {"lines": {1: 0}},
            "regressed.py": {"lines": {1: 1}},
            "unchanged.py": {"lines": {1: 1}}
        }
        head_coverage = {
            "improved.py": {"lines": {1: 1}},
            "regressed.py": {"lines": {1: 0}},
            "unchanged.py": {"lines": {1: 1}}
        }
        changed_files = {"improved.py", "regressed.py", "unchanged.py"}

        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        result = differ.calculate_diff()

        assert result["summary"]["total_files"] == 3
        assert result["summary"]["improved"] == 1
        assert result["summary"]["regressed"] == 1
        assert result["summary"]["unchanged"] == 1
