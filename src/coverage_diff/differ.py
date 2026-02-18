"""Core logic to compare coverage data and calculate deltas."""
from typing import Dict, Any, Set

class CoverageDiffer:
    """Compare coverage data between two versions."""
    
    def __init__(self, base_coverage: Dict[str, Any], head_coverage: Dict[str, Any], changed_files: Set[str]):
        """Initialize with base and head coverage data."""
        self.base_coverage = base_coverage
        self.head_coverage = head_coverage
        self.changed_files = changed_files
    
    def calculate_diff(self) -> Dict[str, Any]:
        """Calculate coverage differences."""
        file_diffs = {}
        
        all_files = set(self.base_coverage.keys()) | set(self.head_coverage.keys())
        
        for file_path in all_files:
            if file_path not in self.changed_files:
                continue
            
            base_data = self.base_coverage.get(file_path, {'lines': {}})
            head_data = self.head_coverage.get(file_path, {'lines': {}})
            
            file_diff = self._calculate_file_diff(base_data, head_data)
            if file_diff:
                file_diffs[file_path] = file_diff
        
        overall_delta = self._calculate_overall_delta(file_diffs)
        
        return {
            'files': file_diffs,
            'overall_delta': overall_delta,
            'summary': self._generate_summary(file_diffs)
        }
    
    def _calculate_file_diff(self, base_data: Dict[str, Any], head_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate diff for a single file."""
        base_lines = base_data.get('lines', {})
        head_lines = head_data.get('lines', {})
        
        base_total = len(base_lines)
        base_covered = sum(1 for hit in base_lines.values() if hit > 0)
        base_pct = (base_covered / base_total * 100) if base_total > 0 else 0
        
        head_total = len(head_lines)
        head_covered = sum(1 for hit in head_lines.values() if hit > 0)
        head_pct = (head_covered / head_total * 100) if head_total > 0 else 0
        
        delta = head_pct - base_pct
        
        lost_coverage = []
        gained_coverage = []
        
        all_lines = set(base_lines.keys()) | set(head_lines.keys())
        for line_num in all_lines:
            base_hit = base_lines.get(line_num, 0)
            head_hit = head_lines.get(line_num, 0)
            
            if base_hit > 0 and head_hit == 0:
                lost_coverage.append(line_num)
            elif base_hit == 0 and head_hit > 0:
                gained_coverage.append(line_num)
        
        return {
            'base_coverage': base_pct,
            'head_coverage': head_pct,
            'delta': delta,
            'lost_coverage': sorted(lost_coverage),
            'gained_coverage': sorted(gained_coverage),
            'base_lines': base_total,
            'head_lines': head_total
        }
    
    def _calculate_overall_delta(self, file_diffs: Dict[str, Any]) -> float:
        """Calculate overall coverage delta."""
        if not file_diffs:
            return 0.0
        
        total_base_lines = sum(f['base_lines'] for f in file_diffs.values())
        total_head_lines = sum(f['head_lines'] for f in file_diffs.values())
        
        if total_base_lines == 0 or total_head_lines == 0:
            return 0.0
        
        weighted_base = sum(f['base_coverage'] * f['base_lines'] for f in file_diffs.values())
        weighted_head = sum(f['head_coverage'] * f['head_lines'] for f in file_diffs.values())
        
        base_avg = weighted_base / total_base_lines
        head_avg = weighted_head / total_head_lines
        
        return head_avg - base_avg
    
    def _generate_summary(self, file_diffs: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary statistics."""
        improved = sum(1 for f in file_diffs.values() if f['delta'] > 0)
        regressed = sum(1 for f in file_diffs.values() if f['delta'] < 0)
        unchanged = sum(1 for f in file_diffs.values() if f['delta'] == 0)
        
        return {
            'total_files': len(file_diffs),
            'improved': improved,
            'regressed': regressed,
            'unchanged': unchanged
        }