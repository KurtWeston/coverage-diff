"""CLI interface for coverage-diff tool."""
import sys
import json
import click
from pathlib import Path
from colorama import init, Fore, Style
from .parser import CoverageParser
from .git import GitOperations
from .differ import CoverageDiffer
from .reporter import CoverageReporter

init(autoreset=True)

@click.group()
@click.version_option()
def cli():
    """Compare code coverage between git commits."""
    pass

@cli.command()
@click.argument('base_ref')
@click.argument('head_ref')
@click.option('--coverage-file', '-c', default='coverage.json', help='Coverage file path')
@click.option('--format', '-f', type=click.Choice(['lcov', 'cobertura', 'json']), default='json', help='Coverage format')
@click.option('--threshold', '-t', type=float, default=0.0, help='Fail if coverage drops by this percentage')
@click.option('--only-regressions', '-r', is_flag=True, help='Show only files with coverage loss')
@click.option('--json-output', '-j', is_flag=True, help='Output results as JSON')
@click.option('--repo-path', '-p', default='.', help='Path to git repository')
def diff(base_ref, head_ref, coverage_file, format, threshold, only_regressions, json_output, repo_path):
    """Compare coverage between BASE_REF and HEAD_REF."""
    try:
        repo_path = Path(repo_path)
        git_ops = GitOperations(repo_path)
        parser = CoverageParser()
        
        base_coverage_path = repo_path / coverage_file
        head_coverage_path = repo_path / coverage_file
        
        if not base_coverage_path.exists() or not head_coverage_path.exists():
            click.echo(f"{Fore.RED}Error: Coverage file not found", err=True)
            sys.exit(1)
        
        base_coverage = parser.parse(base_coverage_path, format)
        head_coverage = parser.parse(head_coverage_path, format)
        
        changed_files = git_ops.get_changed_files(base_ref, head_ref)
        differ = CoverageDiffer(base_coverage, head_coverage, changed_files)
        results = differ.calculate_diff()
        
        if only_regressions:
            results['files'] = {k: v for k, v in results['files'].items() if v['delta'] < 0}
        
        if json_output:
            click.echo(json.dumps(results, indent=2))
        else:
            reporter = CoverageReporter()
            reporter.print_report(results)
        
        if results['overall_delta'] < -threshold:
            click.echo(f"\n{Fore.RED}Coverage dropped by {abs(results['overall_delta']):.2f}% (threshold: {threshold}%)")
            sys.exit(1)
        
        sys.exit(0)
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}", err=True)
        sys.exit(1)

@cli.command()
@click.argument('coverage_file')
@click.option('--format', '-f', type=click.Choice(['lcov', 'cobertura', 'json']), default='json')
def report(coverage_file, format):
    """Generate a coverage report from COVERAGE_FILE."""
    try:
        parser = CoverageParser()
        coverage_data = parser.parse(Path(coverage_file), format)
        
        total_lines = sum(len(data['lines']) for data in coverage_data.values())
        covered_lines = sum(sum(1 for hit in data['lines'].values() if hit > 0) for data in coverage_data.values())
        percentage = (covered_lines / total_lines * 100) if total_lines > 0 else 0
        
        click.echo(f"\n{Fore.CYAN}Coverage Report")
        click.echo(f"Total files: {len(coverage_data)}")
        click.echo(f"Total lines: {total_lines}")
        click.echo(f"Covered lines: {covered_lines}")
        click.echo(f"Coverage: {Fore.GREEN}{percentage:.2f}%")
    except Exception as e:
        click.echo(f"{Fore.RED}Error: {str(e)}", err=True)
        sys.exit(1)

if __name__ == '__main__':
    cli()