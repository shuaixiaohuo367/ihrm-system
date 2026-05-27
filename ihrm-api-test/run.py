import os
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pytest
from utils.logger import get_logger

logger = get_logger(__name__)


def parse_arguments():
    parser = argparse.ArgumentParser(description="iHRM API Automation Test Framework")
    parser.add_argument(
        "-m", "--markers",
        nargs="+",
        default=None,
        help="Run tests with specific markers (e.g., smoke, p0, p1)"
    )
    parser.add_argument(
        "-k", "--keyword",
        type=str,
        default=None,
        help="Run tests matching the keyword expression"
    )
    parser.add_argument(
        "--env",
        type=str,
        default="test",
        choices=["dev", "test", "staging"],
        help="Select environment to run tests"
    )
    parser.add_argument(
        "--report",
        action="store_true",
        default=True,
        help="Generate HTML report"
    )
    parser.add_argument(
        "--report-dir",
        type=str,
        default="reports",
        help="Directory to save reports"
    )
    parser.add_argument(
        "tests",
        nargs="*",
        default=["tests"],
        help="Test files or directories to run"
    )
    return parser.parse_args()


def setup_environment(env: str):
    os.environ["IHRM_ENV"] = env
    logger.info(f"Running tests in {env} environment")


def setup_report_dir(report_dir: str):
    Path(report_dir).mkdir(parents=True, exist_ok=True)


def build_pytest_args(args):
    pytest_args = []

    for test_path in args.tests:
        pytest_args.append(test_path)

    if args.markers:
        marker_expr = " or ".join(args.markers)
        pytest_args.extend(["-m", marker_expr])

    if args.keyword:
        pytest_args.extend(["-k", args.keyword])

    pytest_args.extend(["-v", "--tb=short"])

    if args.report:
        report_path = Path(args.report_dir) / "report.html"
        pytest_args.extend([
            f"--html={report_path}",
            "--self-contained-html"
        ])

    return pytest_args


def main():
    args = parse_arguments()

    setup_environment(args.env)
    setup_report_dir(args.report_dir)

    pytest_args = build_pytest_args(args)

    logger.info(f"Starting pytest with args: {' '.join(pytest_args)}")

    exit_code = pytest.main(pytest_args)

    if exit_code == 0:
        logger.info("All tests passed!")
    else:
        logger.error(f"Tests failed with exit code: {exit_code}")

    return exit_code


if __name__ == "__main__":
    exit(main())
