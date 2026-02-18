"""Tests for git operations."""
import pytest
from pathlib import Path
from git import Repo
from src.coverage_diff.git import GitOperations


class TestGitOperations:
    """Test GitOperations class."""

    @pytest.fixture
    def git_repo(self, tmp_path):
        """Create a temporary git repository."""
        repo = Repo.init(tmp_path)
        
        file1 = tmp_path / "file1.py"
        file1.write_text("print('hello')")
        repo.index.add([str(file1)])
        repo.index.commit("Initial commit")
        
        file1.write_text("print('hello world')")
        file2 = tmp_path / "file2.py"
        file2.write_text("print('new file')")
        repo.index.add([str(file1), str(file2)])
        repo.index.commit("Second commit")
        
        return tmp_path

    def test_init_valid_repo(self, git_repo):
        """Test initialization with valid repository."""
        git_ops = GitOperations(git_repo)
        assert git_ops.repo is not None

    def test_init_invalid_repo(self, tmp_path):
        """Test initialization with invalid repository."""
        with pytest.raises(ValueError, match="Invalid git repository"):
            GitOperations(tmp_path)

    def test_get_changed_files(self, git_repo):
        """Test getting changed files between commits."""
        git_ops = GitOperations(git_repo)
        changed = git_ops.get_changed_files("HEAD~1", "HEAD")
        
        assert "file1.py" in changed
        assert "file2.py" in changed

    def test_get_changed_files_invalid_ref(self, git_repo):
        """Test error handling for invalid git ref."""
        git_ops = GitOperations(git_repo)
        with pytest.raises(ValueError, match="Git error"):
            git_ops.get_changed_files("invalid_ref", "HEAD")

    def test_get_changed_lines(self, git_repo):
        """Test getting changed line numbers."""
        git_ops = GitOperations(git_repo)
        changes = git_ops.get_changed_lines("file1.py", "HEAD~1", "HEAD")
        
        assert "added" in changes
        assert "removed" in changes
        assert isinstance(changes["added"], list)
        assert isinstance(changes["removed"], list)
