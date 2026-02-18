"""Tests for coverage reporter."""
import pytest
from io import StringIO
import sys
from src.coverage_diff.reporter import CoverageReporter


class TestCoverageReporter:
    """Test CoverageReporter class."""

    def test_print_report_with_improvements(self, capsys):
        """Test report printing with coverage improvements."""
        results = {
            "overall_delta": 10.5,
            "summary": {
                "total_files": 2,
                "improved": 1,
                "regressed": 0,
                "unchanged": 1
            },
            "files": {
                "src/main.py": {
                    "base_coverage": 50.0,
                    "head_coverage": 75.0,
                    "delta": 25.0,
                    "lost_coverage": [],
                    "gained_coverage": [5, 6, 7]
                }
            }
        }

        reporter = CoverageReporter()
        reporter.print_report(results)
        captured = capsys.readouterr()

        assert "Coverage Comparison Report" in captured.out
        assert "Total files changed: 2" in captured.out
        assert "Improved: 1" in captured.out
        assert "+10.5" in captured.out or "10.5" in captured.out

    def test_print_report_with_regressions(self, capsys):
        """Test report printing with coverage regressions."""
        results = {
            "overall_delta": -15.0,
            "summary": {
                "total_files": 1,
                "improved": 0,
                "regressed": 1,
                "unchanged": 0
            },
            "files": {
                "src/main.py": {
                    "base_coverage": 80.0,
                    "head_coverage": 65.0,
                    "delta": -15.0,
                    "lost_coverage": [10, 11, 12],
                    "gained_coverage": []
                }
            }
        }

        reporter = CoverageReporter()
        reporter.print_report(results)
        captured = capsys.readouterr()

        assert "Regressed: 1" in captured.out
        assert "Lost coverage on lines" in captured.out
        assert "-15.0" in captured.out or "15.0" in captured.out

    def test_print_report_no_changes(self, capsys):
        """Test report with no coverage changes."""
        results = {
            "overall_delta": 0.0,
            "summary": {
                "total_files": 0,
                "improved": 0,
                "regressed": 0,
                "unchanged": 0
            },
            "files": {}
        }

        reporter = CoverageReporter()
        reporter.print_report(results)
        captured = capsys.readouterr()

        assert "No coverage changes detected" in captured.out

    def test_print_report_truncates_long_line_lists(self, capsys):
        """Test that long line lists are truncated."""
        results = {
            "overall_delta": 5.0,
            "summary": {
                "total_files": 1,
                "improved": 1,
                "regressed": 0,
                "unchanged": 0
            },
            "files": {
                "src/main.py": {
                    "base_coverage": 50.0,
                    "head_coverage": 55.0,
                    "delta": 5.0,
                    "lost_coverage": [],
                    "gained_coverage": list(range(1, 20))
                }
            }
        }

        reporter = CoverageReporter()
        reporter.print_report(results)
        captured = capsys.readouterr()

        assert "... (+" in captured.out
        assert "more)" in captured.out
