"""Tests for coverage parser."""
import pytest
import json
import tempfile
from pathlib import Path
from src.coverage_diff.parser import CoverageParser


class TestCoverageParser:
    """Test CoverageParser class."""

    def test_parse_json_format(self, tmp_path):
        """Test parsing coverage.py JSON format."""
        coverage_data = {
            "files": {
                "src/main.py": {
                    "executed_lines": [1, 2, 5],
                    "missing_lines": [3, 4],
                    "summary": {"percent_covered": 60.0}
                }
            }
        }
        file_path = tmp_path / "coverage.json"
        with open(file_path, 'w') as f:
            json.dump(coverage_data, f)

        parser = CoverageParser()
        result = parser.parse(file_path, 'json')

        assert "src/main.py" in result
        assert result["src/main.py"]["lines"][1] == 1
        assert result["src/main.py"]["lines"][3] == 0
        assert len(result["src/main.py"]["lines"]) == 5

    def test_parse_lcov_format(self, tmp_path):
        """Test parsing LCOV format."""
        lcov_content = """SF:src/main.py
DA:1,1
DA:2,0
DA:3,5
end_of_record
"""
        file_path = tmp_path / "coverage.lcov"
        with open(file_path, 'w') as f:
            f.write(lcov_content)

        parser = CoverageParser()
        result = parser.parse(file_path, 'lcov')

        assert "src/main.py" in result
        assert result["src/main.py"]["lines"][1] == 1
        assert result["src/main.py"]["lines"][2] == 0
        assert result["src/main.py"]["lines"][3] == 5

    def test_parse_cobertura_format(self, tmp_path):
        """Test parsing Cobertura XML format."""
        xml_content = """<?xml version="1.0"?>
<coverage>
  <packages>
    <package>
      <classes>
        <class filename="src/main.py">
          <lines>
            <line number="1" hits="1"/>
            <line number="2" hits="0"/>
            <line number="3" hits="3"/>
          </lines>
        </class>
      </classes>
    </package>
  </packages>
</coverage>
"""
        file_path = tmp_path / "coverage.xml"
        with open(file_path, 'w') as f:
            f.write(xml_content)

        parser = CoverageParser()
        result = parser.parse(file_path, 'cobertura')

        assert "src/main.py" in result
        assert result["src/main.py"]["lines"][1] == 1
        assert result["src/main.py"]["lines"][2] == 0

    def test_parse_unsupported_format(self, tmp_path):
        """Test error on unsupported format."""
        file_path = tmp_path / "coverage.txt"
        file_path.touch()

        parser = CoverageParser()
        with pytest.raises(ValueError, match="Unsupported format"):
            parser.parse(file_path, 'unsupported')

    def test_parse_empty_json(self, tmp_path):
        """Test parsing empty JSON file."""
        file_path = tmp_path / "empty.json"
        with open(file_path, 'w') as f:
            json.dump({"files": {}}, f)

        parser = CoverageParser()
        result = parser.parse(file_path, 'json')

        assert result == {}
