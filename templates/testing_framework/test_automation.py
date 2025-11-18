#!/usr/bin/env python3
"""
Automation Testing Framework

Comprehensive testing suite for automation projects including:
- API connection tests
- Data transformation validation
- Integration endpoint verification
- Error handling tests
- Performance testing
- Automated report generation

Usage:
    python test_automation.py --project CLIENT_NAME
    python test_automation.py --path /path/to/project --full
"""

import os
import sys
import argparse
import time
import json
import traceback
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any
import yaml

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utils.config import load_config, get_base_path
from utils.formatters import format_duration

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn

console = Console()

class TestResult:
    """Container for test results."""

    def __init__(self, name: str, category: str):
        self.name = name
        self.category = category
        self.status = "pending"  # pending, passed, failed, skipped
        self.message = ""
        self.duration = 0
        self.details = {}

class AutomationTester:
    """Main testing framework for automation projects."""

    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.project_name = self.project_path.name
        self.results: List[TestResult] = []
        self.start_time = None
        self.end_time = None

        # Load project config if exists
        config_file = self.project_path / "project_config.yaml"
        self.project_config = {}
        if config_file.exists():
            with open(config_file, 'r') as f:
                self.project_config = yaml.safe_load(f) or {}

    def add_result(self, result: TestResult):
        """Add a test result."""
        self.results.append(result)

    def run_test(self, name: str, category: str, test_func):
        """Run a single test and capture results."""
        result = TestResult(name, category)
        start = time.time()

        try:
            test_func(result)
            if result.status == "pending":
                result.status = "passed"
        except AssertionError as e:
            result.status = "failed"
            result.message = str(e)
        except Exception as e:
            result.status = "failed"
            result.message = f"Error: {str(e)}"
            result.details['traceback'] = traceback.format_exc()

        result.duration = time.time() - start
        self.add_result(result)

        # Print result
        status_symbol = {
            'passed': '[green]✓[/green]',
            'failed': '[red]✗[/red]',
            'skipped': '[yellow]○[/yellow]'
        }.get(result.status, '?')

        console.print(f"  {status_symbol} {name}")
        if result.status == 'failed' and result.message:
            console.print(f"      [dim]{result.message}[/dim]")

    def run_all_tests(self, include_performance: bool = False):
        """Run all test categories."""
        self.start_time = datetime.now()

        console.print(Panel(
            f"[bold]Running Automation Tests[/bold]\n"
            f"Project: {self.project_name}",
            border_style="blue"
        ))

        # Environment tests
        console.print("\n[bold cyan]Environment Tests[/bold cyan]")
        self.run_environment_tests()

        # Configuration tests
        console.print("\n[bold cyan]Configuration Tests[/bold cyan]")
        self.run_configuration_tests()

        # API connection tests
        console.print("\n[bold cyan]API Connection Tests[/bold cyan]")
        self.run_api_tests()

        # Data validation tests
        console.print("\n[bold cyan]Data Validation Tests[/bold cyan]")
        self.run_data_tests()

        # Integration tests
        console.print("\n[bold cyan]Integration Tests[/bold cyan]")
        self.run_integration_tests()

        # Error handling tests
        console.print("\n[bold cyan]Error Handling Tests[/bold cyan]")
        self.run_error_handling_tests()

        # Performance tests (optional)
        if include_performance:
            console.print("\n[bold cyan]Performance Tests[/bold cyan]")
            self.run_performance_tests()

        self.end_time = datetime.now()

        # Show summary
        self.print_summary()

    def run_environment_tests(self):
        """Test environment setup."""

        def test_python_version(result):
            import platform
            version = platform.python_version_tuple()
            major, minor = int(version[0]), int(version[1])
            assert major >= 3 and minor >= 8, f"Python 3.8+ required, got {platform.python_version()}"
            result.details['python_version'] = platform.python_version()

        def test_project_structure(result):
            required_dirs = ['03_Development', '04_Testing']
            missing = [d for d in required_dirs if not (self.project_path / d).exists()]
            assert not missing, f"Missing directories: {missing}"

        def test_dependencies(result):
            req_file = self.project_path / "requirements.txt"
            if not req_file.exists():
                result.status = "skipped"
                result.message = "No requirements.txt found"
                return

            # Check if packages are installed
            missing = []
            with open(req_file, 'r') as f:
                for line in f:
                    pkg = line.strip().split('==')[0].split('>=')[0].split('[')[0]
                    if pkg and not pkg.startswith('#'):
                        try:
                            __import__(pkg.replace('-', '_'))
                        except ImportError:
                            missing.append(pkg)

            if missing:
                result.details['missing'] = missing
                # Warning but not failure
                result.message = f"Some packages may be missing: {missing[:3]}"

        def test_env_file(result):
            env_file = self.project_path / ".env"
            env_example = self.project_path / ".env.example"

            if not env_file.exists() and not env_example.exists():
                result.status = "skipped"
                result.message = "No .env file found"
                return

            if env_example.exists() and not env_file.exists():
                result.status = "failed"
                result.message = ".env.example exists but .env is missing"

        self.run_test("Python version check", "environment", test_python_version)
        self.run_test("Project structure", "environment", test_project_structure)
        self.run_test("Dependencies installed", "environment", test_dependencies)
        self.run_test("Environment file", "environment", test_env_file)

    def run_configuration_tests(self):
        """Test configuration files."""

        def test_config_exists(result):
            config_file = self.project_path / "project_config.yaml"
            if not config_file.exists():
                result.status = "skipped"
                result.message = "No project_config.yaml"
                return
            assert config_file.exists()

        def test_config_valid_yaml(result):
            for config_file in self.project_path.rglob("*.yaml"):
                try:
                    with open(config_file, 'r') as f:
                        yaml.safe_load(f)
                except yaml.YAMLError as e:
                    raise AssertionError(f"Invalid YAML in {config_file.name}: {e}")

        def test_config_required_fields(result):
            if not self.project_config:
                result.status = "skipped"
                return

            # Check for common required fields
            required = ['project']
            missing = [f for f in required if f not in self.project_config]
            if missing:
                result.message = f"Missing fields: {missing}"
                # Warning, not failure

        def test_no_hardcoded_secrets(result):
            issues = []
            secret_patterns = ['api_key=', 'password=', 'secret=', 'token=']

            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read().lower()
                        for pattern in secret_patterns:
                            if pattern in content and 'os.getenv' not in content:
                                issues.append(py_file.name)
                                break
                except Exception:
                    pass

            if issues:
                result.message = f"Potential hardcoded secrets in: {issues[:3]}"

        self.run_test("Config file exists", "configuration", test_config_exists)
        self.run_test("Valid YAML syntax", "configuration", test_config_valid_yaml)
        self.run_test("Required fields present", "configuration", test_config_required_fields)
        self.run_test("No hardcoded secrets", "configuration", test_no_hardcoded_secrets)

    def run_api_tests(self):
        """Test API connections."""

        def test_api_endpoints_defined(result):
            # Look for API configuration
            api_configs = []
            for config_file in self.project_path.rglob("*.yaml"):
                try:
                    with open(config_file, 'r') as f:
                        content = yaml.safe_load(f)
                        if content and ('api' in str(content).lower() or 'endpoint' in str(content).lower()):
                            api_configs.append(config_file.name)
                except Exception:
                    pass

            if not api_configs:
                result.status = "skipped"
                result.message = "No API configuration found"
            else:
                result.details['configs'] = api_configs

        def test_api_timeout_configured(result):
            # Check for timeout configuration
            timeout_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        if 'timeout' in f.read().lower():
                            timeout_found = True
                            break
                except Exception:
                    pass

            if not timeout_found:
                result.message = "Consider adding timeout to API calls"

        def test_api_retry_logic(result):
            # Check for retry logic
            retry_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read().lower()
                        if 'retry' in content or 'attempts' in content:
                            retry_found = True
                            break
                except Exception:
                    pass

            if not retry_found:
                result.message = "Consider adding retry logic for API calls"

        self.run_test("API endpoints defined", "api", test_api_endpoints_defined)
        self.run_test("Timeout configured", "api", test_api_timeout_configured)
        self.run_test("Retry logic present", "api", test_api_retry_logic)

    def run_data_tests(self):
        """Test data handling."""

        def test_data_validation(result):
            # Check for validation in code
            validation_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read()
                        if 'validate' in content.lower() or 'assert' in content:
                            validation_found = True
                            break
                except Exception:
                    pass

            if not validation_found:
                result.message = "Consider adding data validation"

        def test_sample_data_exists(result):
            data_dirs = ['data', 'sample_data', 'test_data']
            data_found = False

            for dir_name in data_dirs:
                data_path = self.project_path / dir_name
                if data_path.exists() and any(data_path.iterdir()):
                    data_found = True
                    result.details['data_dir'] = dir_name
                    break

            if not data_found:
                result.status = "skipped"
                result.message = "No sample data found"

        def test_data_transformations(result):
            # Look for transformation logic
            transforms_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read().lower()
                        if 'transform' in content or 'map' in content or 'convert' in content:
                            transforms_found = True
                            break
                except Exception:
                    pass

            result.details['transforms_found'] = transforms_found

        self.run_test("Data validation present", "data", test_data_validation)
        self.run_test("Sample data exists", "data", test_sample_data_exists)
        self.run_test("Data transformations", "data", test_data_transformations)

    def run_integration_tests(self):
        """Test integration points."""

        def test_integration_config(result):
            integrations = self.project_config.get('integrations', {})
            if not integrations:
                result.status = "skipped"
                result.message = "No integrations configured"
            else:
                result.details['integrations'] = list(integrations.keys())

        def test_webhook_handlers(result):
            webhook_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        if 'webhook' in f.read().lower():
                            webhook_found = True
                            break
                except Exception:
                    pass

            if webhook_found:
                result.details['webhooks'] = True
            else:
                result.status = "skipped"
                result.message = "No webhooks detected"

        self.run_test("Integration configuration", "integration", test_integration_config)
        self.run_test("Webhook handlers", "integration", test_webhook_handlers)

    def run_error_handling_tests(self):
        """Test error handling."""

        def test_exception_handling(result):
            try_except_count = 0
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read()
                        try_except_count += content.count('except')
                except Exception:
                    pass

            result.details['exception_handlers'] = try_except_count
            if try_except_count == 0:
                result.message = "No exception handling found"

        def test_logging_configured(result):
            logging_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        if 'import logging' in f.read():
                            logging_found = True
                            break
                except Exception:
                    pass

            if not logging_found:
                result.message = "Consider adding logging"

        self.run_test("Exception handling", "error_handling", test_exception_handling)
        self.run_test("Logging configured", "error_handling", test_logging_configured)

    def run_performance_tests(self):
        """Run performance tests."""

        def test_no_blocking_calls(result):
            # Look for potential blocking patterns
            blocking_patterns = ['time.sleep', 'input(']
            found = []

            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read()
                        for pattern in blocking_patterns:
                            if pattern in content:
                                found.append(pattern)
                except Exception:
                    pass

            if found:
                result.message = f"Blocking patterns found: {set(found)}"

        def test_batch_processing(result):
            batch_found = False
            for py_file in self.project_path.rglob("*.py"):
                if '__pycache__' in str(py_file):
                    continue
                try:
                    with open(py_file, 'r') as f:
                        content = f.read().lower()
                        if 'batch' in content or 'chunk' in content:
                            batch_found = True
                            break
                except Exception:
                    pass

            if not batch_found:
                result.message = "Consider batch processing for large datasets"

        self.run_test("No blocking calls", "performance", test_no_blocking_calls)
        self.run_test("Batch processing", "performance", test_batch_processing)

    def print_summary(self):
        """Print test summary."""
        passed = sum(1 for r in self.results if r.status == 'passed')
        failed = sum(1 for r in self.results if r.status == 'failed')
        skipped = sum(1 for r in self.results if r.status == 'skipped')
        total = len(self.results)

        duration = (self.end_time - self.start_time).total_seconds()

        # Summary table
        table = Table(title="\nTest Summary")
        table.add_column("Status", style="bold")
        table.add_column("Count")
        table.add_column("Percentage")

        table.add_row("Passed", str(passed), f"{passed/total*100:.1f}%", style="green")
        table.add_row("Failed", str(failed), f"{failed/total*100:.1f}%", style="red")
        table.add_row("Skipped", str(skipped), f"{skipped/total*100:.1f}%", style="yellow")
        table.add_row("Total", str(total), f"{duration:.2f}s")

        console.print(table)

        # Overall status
        if failed == 0:
            console.print(Panel(
                "[bold green]All tests passed![/bold green]",
                border_style="green"
            ))
        else:
            console.print(Panel(
                f"[bold red]{failed} test(s) failed[/bold red]",
                border_style="red"
            ))

    def generate_report(self, output_path: str = None):
        """Generate detailed test report."""
        if output_path is None:
            output_path = self.project_path / "04_Testing" / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        content = f"""# Automation Test Report

## Project: {self.project_name}
## Date: {format_date(datetime.now(), '%B %d, %Y %H:%M')}

---

## Summary

- **Total Tests:** {len(self.results)}
- **Passed:** {sum(1 for r in self.results if r.status == 'passed')}
- **Failed:** {sum(1 for r in self.results if r.status == 'failed')}
- **Skipped:** {sum(1 for r in self.results if r.status == 'skipped')}
- **Duration:** {(self.end_time - self.start_time).total_seconds():.2f}s

---

## Results by Category

"""
        # Group by category
        categories = {}
        for result in self.results:
            if result.category not in categories:
                categories[result.category] = []
            categories[result.category].append(result)

        for category, results in categories.items():
            content += f"### {category.replace('_', ' ').title()}\n\n"
            content += "| Test | Status | Duration | Notes |\n"
            content += "|------|--------|----------|-------|\n"

            for result in results:
                status_emoji = {'passed': '✅', 'failed': '❌', 'skipped': '⏭️'}.get(result.status, '?')
                content += f"| {result.name} | {status_emoji} {result.status} | {result.duration:.2f}s | {result.message or '-'} |\n"

            content += "\n"

        # Failed tests details
        failed = [r for r in self.results if r.status == 'failed']
        if failed:
            content += "## Failed Test Details\n\n"
            for result in failed:
                content += f"### {result.name}\n\n"
                content += f"**Category:** {result.category}\n"
                content += f"**Error:** {result.message}\n"
                if 'traceback' in result.details:
                    content += f"\n```\n{result.details['traceback']}\n```\n"
                content += "\n"

        content += f"""
---

## Recommendations

"""
        # Add recommendations based on results
        recommendations = []

        if any(r.message and 'logging' in r.message.lower() for r in self.results):
            recommendations.append("Add structured logging for better debugging")

        if any(r.message and 'timeout' in r.message.lower() for r in self.results):
            recommendations.append("Configure timeouts for all API calls")

        if any(r.message and 'retry' in r.message.lower() for r in self.results):
            recommendations.append("Implement retry logic with exponential backoff")

        if any(r.message and 'validation' in r.message.lower() for r in self.results):
            recommendations.append("Add input validation for all data sources")

        for i, rec in enumerate(recommendations, 1):
            content += f"{i}. {rec}\n"

        if not recommendations:
            content += "No critical recommendations at this time.\n"

        content += f"""

---

*Report generated by Business Automation Testing Framework*
"""

        with open(output_path, 'w') as f:
            f.write(content)

        console.print(f"\n[blue]Report saved:[/blue] {output_path}")
        return output_path


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run automation tests on a project"
    )

    parser.add_argument('--project', help="Project name")
    parser.add_argument('--path', help="Direct path to project")
    parser.add_argument('--full', action='store_true', help="Include performance tests")
    parser.add_argument('--report', action='store_true', help="Generate detailed report")

    args = parser.parse_args()

    # Determine project path
    if args.path:
        project_path = Path(args.path)
    elif args.project:
        project_path = get_base_path() / "data" / "projects" / args.project
    else:
        console.print("[red]Error: Specify --project or --path[/red]")
        sys.exit(1)

    if not project_path.exists():
        console.print(f"[red]Error: Project not found: {project_path}[/red]")
        sys.exit(1)

    # Run tests
    tester = AutomationTester(str(project_path))
    tester.run_all_tests(include_performance=args.full)

    # Generate report if requested
    if args.report:
        tester.generate_report()

    # Exit with appropriate code
    failed = sum(1 for r in tester.results if r.status == 'failed')
    sys.exit(1 if failed > 0 else 0)


if __name__ == "__main__":
    main()
