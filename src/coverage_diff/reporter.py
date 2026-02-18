"""Generate human-readable coverage reports."""
from typing import Dict, Any
from colorama import Fore, Style

class CoverageReporter:
    """Generate formatted coverage reports."""
    
    def print_report(self, results: Dict[str, Any]) -> None:
        """Print formatted coverage report to console."""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}Coverage Comparison Report")
        print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")
        
        self._print_summary(results['summary'], results['overall_delta'])
        self._print_file_details(results['files'])
    
    def _print_summary(self, summary: Dict[str, Any], overall_delta: float) -> None:
        """Print summary statistics."""
        print(f"{Fore.YELLOW}Summary:")
        print(f"  Total files changed: {summary['total_files']}")
        print(f"  {Fore.GREEN}Improved: {summary['improved']}")
        print(f"  {Fore.RED}Regressed: {summary['regressed']}")
        print(f"  Unchanged: {summary['unchanged']}")
        
        delta_color = Fore.GREEN if overall_delta >= 0 else Fore.RED
        delta_sign = '+' if overall_delta >= 0 else ''
        print(f"\n  Overall coverage change: {delta_color}{delta_sign}{overall_delta:.2f}%{Style.RESET_ALL}\n")
    
    def _print_file_details(self, file_diffs: Dict[str, Any]) -> None:
        """Print detailed file-by-file coverage changes."""
        if not file_diffs:
            print(f"{Fore.YELLOW}No coverage changes detected.{Style.RESET_ALL}")
            return
        
        print(f"{Fore.YELLOW}File Details:{Style.RESET_ALL}\n")
        
        sorted_files = sorted(file_diffs.items(), key=lambda x: x[1]['delta'])
        
        for file_path, diff in sorted_files:
            delta = diff['delta']
            delta_color = Fore.GREEN if delta >= 0 else Fore.RED
            delta_sign = '+' if delta >= 0 else ''
            
            print(f"  {Fore.CYAN}{file_path}{Style.RESET_ALL}")
            print(f"    Base: {diff['base_coverage']:.2f}% | Head: {diff['head_coverage']:.2f}% | "
                  f"Delta: {delta_color}{delta_sign}{delta:.2f}%{Style.RESET_ALL}")
            
            if diff['lost_coverage']:
                lines_str = ', '.join(str(l) for l in diff['lost_coverage'][:10])
                if len(diff['lost_coverage']) > 10:
                    lines_str += f" ... (+{len(diff['lost_coverage']) - 10} more)"
                print(f"    {Fore.RED}Lost coverage on lines: {lines_str}{Style.RESET_ALL}")
            
            if diff['gained_coverage']:
                lines_str = ', '.join(str(l) for l in diff['gained_coverage'][:10])
                if len(diff['gained_coverage']) > 10:
                    lines_str += f" ... (+{len(diff['gained_coverage']) - 10} more)"
                print(f"    {Fore.GREEN}Gained coverage on lines: {lines_str}{Style.RESET_ALL}")
            
            print()