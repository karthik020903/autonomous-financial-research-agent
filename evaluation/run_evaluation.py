import json
import sys
import unittest

from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
EVALUATION_DIR = PROJECT_ROOT / "evaluation"

sys.path.insert(0, str(PROJECT_ROOT))


TEST_GROUPS = {
    "Financial Verification": "test_financial_evaluation",
    "Multi-Agent Reliability": "test_multi_agent_reliability",
    "SEC Evidence and Provenance": "test_sec_evidence",
    "Gemini Report Quality": "test_report_quality",
    "Checkpoint Recovery": "test_checkpoint_recovery",
}


class EvaluationResult(unittest.TextTestResult):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.test_records = []

    def addSuccess(self, test):
        super().addSuccess(test)

        self.test_records.append({
            "test": str(test),
            "status": "passed",
        })

    def addFailure(self, test, err):
        super().addFailure(test, err)

        self.test_records.append({
            "test": str(test),
            "status": "failed",
            "details": self._exc_info_to_string(err, test),
        })

    def addError(self, test, err):
        super().addError(test, err)

        self.test_records.append({
            "test": str(test),
            "status": "error",
            "details": self._exc_info_to_string(err, test),
        })

    def addSkip(self, test, reason):
        super().addSkip(test, reason)

        self.test_records.append({
            "test": str(test),
            "status": "skipped",
            "details": reason,
        })


def run_evaluation():

    loader = unittest.TestLoader()

    runner = unittest.TextTestRunner(
        verbosity=2,
        resultclass=EvaluationResult,
    )

    evaluation_results = {}

    total_tests = 0
    total_passed = 0
    total_failed = 0
    total_errors = 0
    total_skipped = 0

    for group_name, module_name in TEST_GROUPS.items():

        print(f"\nEvaluating: {group_name}")

        suite = loader.loadTestsFromName(
            f"evaluation.{module_name}"
        )

        result = runner.run(suite)

        passed = (
            result.testsRun
            - len(result.failures)
            - len(result.errors)
            - len(result.skipped)
            - len(result.expectedFailures)
            - len(result.unexpectedSuccesses)
        )

        failed = (
            len(result.failures)
            + len(result.unexpectedSuccesses)
        )

        errors = len(result.errors)
        skipped = len(result.skipped)

        total_tests += result.testsRun
        total_passed += passed
        total_failed += failed
        total_errors += errors
        total_skipped += skipped

        evaluation_results[group_name] = {
            "tests_run": result.testsRun,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "success": result.wasSuccessful(),
            "test_records": result.test_records,
        }

    pass_rate = (
        round(total_passed / total_tests * 100, 2)
        if total_tests
        else 0.0
    )

    overall_success = (
        total_tests > 0
        and total_failed == 0
        and total_errors == 0
        and total_skipped == 0
        and all(
            group["success"]
            for group in evaluation_results.values()
        )
    )

    report = {
        "project": "Autonomous Financial Research Agent",
        "evaluation_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "summary": {
            "total_tests": total_tests,
            "passed": total_passed,
            "failed": total_failed,
            "errors": total_errors,
            "skipped": total_skipped,
            "pass_rate": pass_rate,
            "overall_success": overall_success,
        },
        "groups": evaluation_results,
        "limitations": [
            "Most tests use synthetic or mocked data.",
            "Live SEC and Yahoo Finance accuracy is not independently verified.",
            "Gemini report scoring is heuristic.",
            "Checkpoint recovery tests use an isolated LangGraph workflow.",
            "Full production end-to-end validation remains separate.",
        ],
    }

    json_path = (
        EVALUATION_DIR / "final_evaluation_report.json"
    )

    markdown_path = (
        EVALUATION_DIR / "final_evaluation_report.md"
    )

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            default=str,
        )

    lines = [
        "# Autonomous Financial Research Agent",
        "",
        "## Final Automated Evaluation Report",
        "",
        f"Generated: {report['evaluation_timestamp']}",
        "",
        "## Summary",
        "",
        f"- Total tests: {total_tests}",
        f"- Passed: {total_passed}",
        f"- Failed: {total_failed}",
        f"- Errors: {total_errors}",
        f"- Skipped: {total_skipped}",
        f"- Pass rate: {pass_rate}%",
        f"- Overall success: {overall_success}",
        "",
        "## Evaluation Categories",
        "",
        "| Category | Tests | Passed | Failed | Errors | Skipped |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for name, group in evaluation_results.items():
        lines.append(
            f"| {name} | "
            f"{group['tests_run']} | "
            f"{group['passed']} | "
            f"{group['failed']} | "
            f"{group['errors']} | "
            f"{group['skipped']} |"
        )

    lines.extend([
        "",
        "## Limitations",
        "",
    ])

    for limitation in report["limitations"]:
        lines.append(f"- {limitation}")

    lines.extend([
        "",
        "## Conclusion",
        "",
        (
            "The automated evaluation suite passed."
            if overall_success
            else "The automated evaluation suite requires attention."
        ),
        "",
        "This result does not certify live financial accuracy.",
    ])

    markdown_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    print("\nFINAL EVALUATION SUMMARY")
    print(f"Tests: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Errors: {total_errors}")
    print(f"Skipped: {total_skipped}")
    print(f"Pass Rate: {pass_rate}%")
    print(f"Overall Success: {overall_success}")

    print(f"\nJSON Report: {json_path}")
    print(f"Markdown Report: {markdown_path}")

    return overall_success


if __name__ == "__main__":
    success = run_evaluation()
    sys.exit(0 if success else 1)