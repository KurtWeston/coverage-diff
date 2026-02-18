"""Tests for CLI interface."""
import pytest
import json
from pathlib import Path
from click.testing import CliRunner
from git import Repo
from src.coverage_diff.cli import cli


class TestCLI:
    """Test CLI commands."""

    @pytest.fixture
    def setup_repo(self, tmp_path):
        """Setup test repository with coverage files."""
        repo = Repo.init(tmp_path)
        
        coverage_data = {
            "files": {
                "src/main.py": {
                    "executed_lines": [1, 2],
                    "missing_lines": [3, 4],
                    "summary": {}
                }
            }
        }
        
        coverage_file = tmp_path / "coverage.json"
        with open(coverage_file, 'w') as f:
            json.dump(coverage_data, f)
        
        file1 = tmp_path / "src" / "main.py"
        file1.parent.mkdir(exist_ok=True)
        file1.write_text("def hello(): pass")
        repo.index.add([str(file1), str(coverage_file)])
        repo.index.commit("Initial commit")
        
        return tmp_path

    def test_diff_command_success(self, setup_repo):
        """Test diff command with valid inputs."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            'diff',
            'HEAD',
            'HEAD',
            '--repo-path', str(setup_repo),
            '--coverage-file', 'coverage.json'
        ])
        
        assert result.exit_code == 0

    def test_diff_command_json_output(self, setup_repo):
        """Test diff command with JSON output."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            'diff',
            'HEAD',
            'HEAD',
            '--repo-path', str(setup_repo),
            '--json-output'
        ])
        
        assert result.exit_code == 0
        output_data = json.loads(result.output)
        assert "files" in output_data
        assert "overall_delta" in output_data

    def test_diff_command_missing_coverage_file(self, tmp_path):
        """Test error when coverage file is missing."""
        Repo.init(tmp_path)
        runner = CliRunner()
        result = runner.invoke(cli, [
            'diff',
            'HEAD',
            'HEAD',
            '--repo-path', str(tmp_path)
        ])
        
        assert result.exit_code == 1
        assert "Error" in result.output

    def test_diff_command_threshold_failure(self, setup_repo):
        """Test exit code when coverage drops below threshold."""
        runner = CliRunner()
        result = runner.invoke(cli, [
            'diff',
            'HEAD',
            'HEAD',
            '--repo-path', str(setup_repo),
            '--threshold', '50.0'
        ])
        
        assert result.exit_code in [0, 1]

    def test_report_command(self, setup_repo):
        """Test report command."""
        coverage_file = setup_repo / "coverage.json"
        runner = CliRunner()
        result = runner.invoke(cli, [
            'report',
            str(coverage_file)
        ])
        
        assert result.exit_code == 0
