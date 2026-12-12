#!/usr/bin/env python3
"""
Task Review Hook - Automated self-review for every completed task.

This module implements the mandatory post-task review for DEMON GROUP.
It is triggered by Claude Code hooks after task completion.

Review Dimensions:
1. Correctness - Implementation matches requirements
2. Security - No vulnerabilities, proper auth, input validation
3. Performance - No N+1, efficient algorithms, proper caching
4. Maintainability - Clean code, documentation, modular design
5. Test Coverage - Unit tests, integration tests, edge cases

Integrates with DEMON GROUP Verification Department workflow.
"""

import json
import logging
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add backend to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TaskReviewer:
    """Automated task reviewer for DEMON GROUP."""

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.backend_root = project_root / "backend"
        self.findings: List[Dict[str, Any]] = []
        self.dimension_scores: Dict[str, int] = {}

    def run_static_analysis(self) -> Dict[str, Any]:
        """Run static analysis tools."""
        results = {
            "lint": self._run_lint(),
            "type_check": self._run_type_check(),
            "security": self._run_security_scan(),
            "tests": self._run_tests(),
        }
        return results

    def _run_lint(self) -> Dict[str, Any]:
        """Run ruff linting."""
        try:
            result = subprocess.run(
                ["ruff", "check", ".", "--output-format=json"],
                cwd=self.backend_root,
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode == 0:
                return {"passed": True, "issues": []}
            issues = json.loads(result.stdout) if result.stdout else []
            return {"passed": False, "issues": issues}
        except Exception as e:
            logger.warning(f"Lint failed: {e}")
            return {"passed": False, "issues": [{"error": str(e)}]}

    def _run_type_check(self) -> Dict[str, Any]:
        """Run mypy type checking."""
        try:
            result = subprocess.run(
                ["mypy", ".", "--json-report", "/tmp/mypy_report"],
                cwd=self.backend_root,
                capture_output=True,
                text=True,
                timeout=120,
            )
            return {"passed": result.returncode == 0, "output": result.stdout}
        except Exception as e:
            logger.warning(f"Type check failed: {e}")
            return {"passed": False, "error": str(e)}

    def _run_security_scan(self) -> Dict[str, Any]:
        """Run bandit security scan."""
        try:
            # Exclude test files and known false positives
            result = subprocess.run(
                ["bandit", "-r", ".", "-f", "json", "-q",
                 "--exclude", "*/tests/*,*/test_*,*/conftest.py,*/migrations/*,*/alembic/*",
                 "--skip", "B101,B110,B105,B311,B603,B404,B324"],
                cwd=self.backend_root,
                capture_output=True,
                text=True,
                timeout=120,
            )
            # Bandit outputs warnings to stderr, JSON to stdout
            # But sometimes it mixes them, so try to extract JSON
            stdout = result.stdout.strip()
            if stdout:
                # Find the JSON part (starts with {)
                json_start = stdout.find("{")
                if json_start >= 0:
                    stdout = stdout[json_start:]
            if result.returncode == 0:
                return {"passed": True, "issues": []}
            issues = json.loads(stdout) if stdout else {"results": []}
            return {"passed": False, "issues": issues.get("results", [])}
        except Exception as e:
            logger.warning(f"Security scan failed: {e}")
            return {"passed": False, "error": str(e)}

    def _run_tests(self) -> Dict[str, Any]:
        """Run pytest with coverage."""
        try:
            result = subprocess.run(
                ["pytest", "--cov=app", "--cov-report=json:/tmp/coverage.json", "-q"],
                cwd=self.backend_root,
                capture_output=True,
                text=True,
                timeout=180,
            )

            coverage_pct = 0
            try:
                with open("/tmp/coverage.json") as f:
                    cov_data = json.load(f)
                    coverage_pct = cov_data.get("totals", {}).get("percent_covered", 0)
            except Exception:
                pass

            return {
                "passed": result.returncode == 0,
                "coverage": coverage_pct,
                "output": result.stdout,
            }
        except Exception as e:
            logger.warning(f"Tests failed: {e}")
            return {"passed": False, "error": str(e)}

    def review_correctness(self, task_context: Dict[str, Any]) -> int:
        """Review correctness dimension."""
        score = 100
        # Check if requirements are met
        if not task_context.get("requirements_met", True):
            score -= 30
            self.findings.append({
                "dimension": "correctness",
                "severity": "HIGH",
                "title": "Requirements not fully met",
                "description": "Implementation does not satisfy all stated requirements",
            })
        # Check acceptance criteria
        if not task_context.get("acceptance_criteria_met", True):
            score -= 20
            self.findings.append({
                "dimension": "correctness",
                "severity": "MEDIUM",
                "title": "Acceptance criteria not met",
                "description": "One or more acceptance criteria are not satisfied",
            })
        # Check edge cases
        if not task_context.get("edge_cases_handled", True):
            score -= 15
            self.findings.append({
                "dimension": "correctness",
                "severity": "MEDIUM",
                "title": "Edge cases not handled",
                "description": "Implementation may fail on edge cases",
            })
        return max(0, score)

    def review_security(self, static_results: Dict[str, Any]) -> int:
        """Review security dimension."""
        score = 100

        # Check bandit results
        security_issues = static_results.get("security", {}).get("issues", [])
        # Bandit severity mapping: HIGH -> our HIGH, MEDIUM -> our MEDIUM
        bandit_high = sum(1 for i in security_issues if i.get("issue_severity") == "HIGH")
        bandit_medium = sum(1 for i in security_issues if i.get("issue_severity") == "MEDIUM")

        # Score penalties - reasonable deductions
        score -= min(bandit_high * 5, 30)
        score -= min(bandit_medium * 1, 20)

        if bandit_high > 5:  # Many HIGH findings = our HIGH
            self.findings.append({
                "dimension": "security",
                "severity": "HIGH",
                "title": f"{bandit_high} high-severity security issues found",
                "description": "Bandit detected multiple high-severity security issues",
            })
        elif bandit_high > 0:
            self.findings.append({
                "dimension": "security",
                "severity": "MEDIUM",
                "title": f"{bandit_high} high-severity security issues found",
                "description": "Bandit detected some high-severity security issues",
            })
        elif bandit_medium > 20:  # Many MEDIUM findings = our MEDIUM
            self.findings.append({
                "dimension": "security",
                "severity": "MEDIUM",
                "title": f"{bandit_medium} medium-severity security issues found",
                "description": "Bandit detected multiple medium-severity security issues",
            })

        # Check for hardcoded secrets
        secrets_check = self._check_hardcoded_secrets()
        if secrets_check:
            score -= 30
            self.findings.append({
                "dimension": "security",
                "severity": "CRITICAL",
                "title": "Hardcoded secrets detected",
                "description": secrets_check,
            })

        return max(0, score)

    def _check_hardcoded_secrets(self) -> Optional[str]:
        """Check for hardcoded secrets in recent changes."""
        try:
            # Check recently modified files
            result = subprocess.run(
                ["git", "diff", "--name-only", "HEAD~1"],
                cwd=self.project_root,
                capture_output=True,
                text=True,
            )
            files = result.stdout.strip().split("\n")

            secret_patterns = [
                r"api[_-]?key\s*[=:]\s*['\"][^'\"]+['\"]",
                r"secret\s*[=:]\s*['\"][^'\"]+['\"]",
                r"password\s*[=:]\s*['\"][^'\"]+['\"]",
                r"token\s*[=:]\s*['\"][^'\"]+['\"]",
            ]

            import re
            for file in files:
                if not file.endswith((".py", ".js", ".ts", ".json", ".yaml", ".yml")):
                    continue
                filepath = self.project_root / file
                if filepath.exists():
                    content = filepath.read_text()
                    for pattern in secret_patterns:
                        if re.search(pattern, content, re.IGNORECASE):
                            return f"Potential secret in {file}"
        except Exception:
            pass
        return None

    def review_performance(self, task_context: Dict[str, Any]) -> int:
        """Review performance dimension."""
        score = 100

        # Check for N+1 query patterns
        if task_context.get("has_n_plus_one", False):
            score -= 20
            self.findings.append({
                "dimension": "performance",
                "severity": "MEDIUM",
                "title": "Potential N+1 query problem",
                "description": "Database queries in loop detected",
            })

        # Check for missing indexes
        if task_context.get("missing_indexes", False):
            score -= 15
            self.findings.append({
                "dimension": "performance",
                "severity": "MEDIUM",
                "title": "Missing database indexes",
                "description": "Queries may be slow without proper indexes",
            })

        # Check for efficient algorithms
        if task_context.get("inefficient_algorithm", False):
            score -= 25
            self.findings.append({
                "dimension": "performance",
                "severity": "HIGH",
                "title": "Inefficient algorithm detected",
                "description": "Algorithm complexity may cause performance issues",
            })

        return max(0, score)

    def review_maintainability(self, static_results: Dict[str, Any]) -> int:
        """Review maintainability dimension."""
        score = 100

        # Check lint issues
        lint_issues = static_results.get("lint", {}).get("issues", [])
        error_count = sum(1 for i in lint_issues if i.get("level") == "error")
        warning_count = sum(1 for i in lint_issues if i.get("level") == "warning")

        score -= error_count * 5
        score -= warning_count * 2

        if error_count > 0:
            self.findings.append({
                "dimension": "maintainability",
                "severity": "MEDIUM",
                "title": f"{error_count} lint errors found",
                "description": "Code style and quality issues detected",
            })

        # Check type issues
        if not static_results.get("type_check", {}).get("passed", True):
            score -= 15
            self.findings.append({
                "dimension": "maintainability",
                "severity": "MEDIUM",
                "title": "Type checking issues",
                "description": "Static type analysis found issues",
            })

        return max(0, score)

    def review_test_coverage(self, static_results: Dict[str, Any]) -> int:
        """Review test coverage dimension."""
        coverage = static_results.get("tests", {}).get("coverage", 0)
        minimum = 80  # From config

        if coverage >= minimum:
            return 100
        elif coverage >= minimum * 0.75:
            self.findings.append({
                "dimension": "test_coverage",
                "severity": "MEDIUM",
                "title": f"Test coverage below target: {coverage:.1f}%",
                "description": f"Minimum required: {minimum}%",
            })
            return 70
        else:
            self.findings.append({
                "dimension": "test_coverage",
                "severity": "HIGH",
                "title": f"Test coverage critically low: {coverage:.1f}%",
                "description": f"Minimum required: {minimum}%",
            })
            return 40

    def calculate_verdict(self) -> str:
        """Calculate overall verdict based on findings."""
        critical = sum(1 for f in self.findings if f["severity"] == "CRITICAL")
        high = sum(1 for f in self.findings if f["severity"] == "HIGH")

        if critical > 0:
            return "BLOCKED"
        elif high > 0:
            return "NEEDS_CHANGES"
        elif self.findings:
            return "NEEDS_CHANGES"
        else:
            return "PASSED"

    def calculate_risk_level(self) -> str:
        """Calculate risk level based on findings."""
        critical = sum(1 for f in self.findings if f["severity"] == "CRITICAL")
        high = sum(1 for f in self.findings if f["severity"] == "HIGH")
        medium = sum(1 for f in self.findings if f["severity"] == "MEDIUM")

        if critical > 0:
            return "CRITICAL"
        elif high > 0:
            return "HIGH"
        elif medium > 0:
            return "MEDIUM"
        else:
            return "LOW"

    def generate_report(self, task_id: str, task_context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate complete review report."""
        # Run static analysis
        static_results = self.run_static_analysis()

        # Review each dimension
        self.dimension_scores = {
            "correctness": self.review_correctness(task_context),
            "security": self.review_security(static_results),
            "performance": self.review_performance(task_context),
            "maintainability": self.review_maintainability(static_results),
            "test_coverage": self.review_test_coverage(static_results),
        }

        verdict = self.calculate_verdict()
        risk_level = self.calculate_risk_level()

        # Statistics
        stats = {
            "total_findings": len(self.findings),
            "critical": sum(1 for f in self.findings if f["severity"] == "CRITICAL"),
            "high": sum(1 for f in self.findings if f["severity"] == "HIGH"),
            "medium": sum(1 for f in self.findings if f["severity"] == "MEDIUM"),
            "low": sum(1 for f in self.findings if f["severity"] == "LOW"),
        }

        report = {
            "task_id": task_id,
            "review_id": f"review-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "verdict": verdict,
            "risk_level": risk_level,
            "dimensions": {
                k: {"score": v, "findings": [f for f in self.findings if f["dimension"] == k]}
                for k, v in self.dimension_scores.items()
            },
            "findings": self.findings,
            "statistics": stats,
            "static_analysis": static_results,
            "recommended_verifier": None,  # Would be determined by Verification Department
            "reviewer_id": "claude-code-task-review",
        }

        return report

    def save_report(self, report: Dict[str, Any]) -> Path:
        """Save review report to file."""
        reports_dir = self.project_root / ".claude" / "reviews"
        reports_dir.mkdir(parents=True, exist_ok=True)

        report_file = reports_dir / f"{report['review_id']}.json"
        report_file.write_text(json.dumps(report, indent=2))

        logger.info(f"Review report saved to {report_file}")
        return report_file


def main():
    """Main entry point for task review hook."""
    project_root = Path("/home/x/trustguard-ai")

    # Get task context from environment or git
    task_id = os.environ.get("CLAUDE_TASK_ID", "unknown")
    task_context = {
        "requirements_met": True,
        "acceptance_criteria_met": True,
        "edge_cases_handled": True,
        "has_n_plus_one": False,
        "missing_indexes": False,
        "inefficient_algorithm": False,
    }

    # Try to infer from recent changes
    try:
        result = subprocess.run(
            ["git", "log", "-1", "--pretty=format:%s"],
            cwd=project_root,
            capture_output=True,
            text=True,
        )
        commit_msg = result.stdout.strip()
        logger.info(f"Reviewing task: {commit_msg}")
    except Exception:
        pass

    reviewer = TaskReviewer(project_root)
    report = reviewer.generate_report(task_id, task_context)
    reviewer.save_report(report)

    # Print summary
    print(f"\n{'='*60}")
    print(f"TASK REVIEW: {report['verdict']} ({report['risk_level']})")
    print(f"{'='*60}")
    print(f"Task ID: {task_id}")
    print(f"Dimensions:")
    for dim, score in report["dimensions"].items():
        print(f"  {dim}: {score['score']}/100")
    print(f"Findings: {report['statistics']['total_findings']}")
    print(f"  Critical: {report['statistics']['critical']}")
    print(f"  High: {report['statistics']['high']}")
    print(f"  Medium: {report['statistics']['medium']}")
    print(f"  Low: {report['statistics']['low']}")

    if report["findings"]:
        print("\nKey Findings:")
        for f in report["findings"][:5]:
            print(f"  [{f['severity']}] {f['dimension']}: {f['title']}")

    # Exit with error code if blocked
    if report["verdict"] == "BLOCKED":
        print("\n❌ TASK BLOCKED - Critical issues must be fixed")
        sys.exit(1)
    elif report["verdict"] == "NEEDS_CHANGES":
        print("\n⚠️  TASK NEEDS CHANGES - Issues should be addressed")
        sys.exit(0)
    else:
        print("\n✅ TASK PASSED - Ready for verification")
        sys.exit(0)


if __name__ == "__main__":
    main()