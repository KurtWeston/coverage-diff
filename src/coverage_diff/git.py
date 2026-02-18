"""Git operations for extracting diffs and changed lines."""
from pathlib import Path
from typing import Set, Dict, List
from git import Repo
from git.exc import GitCommandError

class GitOperations:
    """Handle git operations for coverage comparison."""
    
    def __init__(self, repo_path: Path):
        """Initialize with repository path."""
        try:
            self.repo = Repo(repo_path)
        except Exception as e:
            raise ValueError(f"Invalid git repository: {e}")
    
    def get_changed_files(self, base_ref: str, head_ref: str) -> Set[str]:
        """Get list of files changed between two refs."""
        try:
            base_commit = self.repo.commit(base_ref)
            head_commit = self.repo.commit(head_ref)
            
            diff_index = base_commit.diff(head_commit)
            changed_files = set()
            
            for diff in diff_index:
                if diff.a_path:
                    changed_files.add(diff.a_path)
                if diff.b_path:
                    changed_files.add(diff.b_path)
            
            return changed_files
        except GitCommandError as e:
            raise ValueError(f"Git error: {e}")
    
    def get_changed_lines(self, file_path: str, base_ref: str, head_ref: str) -> Dict[str, List[int]]:
        """Get changed line numbers for a specific file."""
        try:
            base_commit = self.repo.commit(base_ref)
            head_commit = self.repo.commit(head_ref)
            
            diff_index = base_commit.diff(head_commit, paths=file_path, create_patch=True)
            
            added_lines = []
            removed_lines = []
            
            for diff in diff_index:
                if diff.diff:
                    diff_text = diff.diff.decode('utf-8', errors='ignore')
                    current_line = 0
                    
                    for line in diff_text.split('\n'):
                        if line.startswith('@@'):
                            parts = line.split()
                            if len(parts) >= 3:
                                new_start = parts[2].split(',')[0].lstrip('+')
                                current_line = int(new_start) if new_start.isdigit() else 0
                        elif line.startswith('+') and not line.startswith('+++'):
                            added_lines.append(current_line)
                            current_line += 1
                        elif line.startswith('-') and not line.startswith('---'):
                            removed_lines.append(current_line)
                        elif not line.startswith('-'):
                            current_line += 1
            
            return {'added': added_lines, 'removed': removed_lines}
        except Exception as e:
            return {'added': [], 'removed': []}
    
    def get_file_at_ref(self, file_path: str, ref: str) -> str:
        """Get file content at specific ref."""
        try:
            commit = self.repo.commit(ref)
            return commit.tree[file_path].data_stream.read().decode('utf-8')
        except Exception:
            return ""