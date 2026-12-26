#!/usr/bin/env python3
"""Runnable CLI demo for the Python Log Analyzer vertical-slice POC."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import List, Optional

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.log_analyzer import analyze_file, export_csv, export_json  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Streaming Python CLI Log Analyzer (stdlib-only POC)."
    )
    parser.add_argument(
        "--input",
        default=str(ROOT / "sample_logs" / "app_sample.log"),
        help="Path to a .log or .txt file (defaults to synthetic sample log).",
    )
    parser.add_argument(
        "--level",
        action="append",
        dest="levels",
        default=None,
        help="Filter by log level (repeatable: INFO, WARNING, ERROR, CRITICAL).",
    )
    parser.add_argument(
        "--keyword",
        default=None,
        help="Case-insensitive keyword filter applied to log messages.",
    )
    parser.add_argument(
        "--top-errors",
        type=int,
        default=5,
        help="Maximum number of frequent ERROR/CRITICAL messages to list.",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="Optional path to export the structured JSON report.",
    )
    parser.add_argument(
        "--csv-out",
        default=None,
        help="Optional path to export the CSV summary report.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    report = analyze_file(
        Path(args.input),
        levels=args.levels,
        keyword=args.keyword,
        top_n_errors=args.top_errors,
    )
    if args.json_out:
        export_json(report, Path(args.json_out))
    if args.csv_out:
        export_csv(report, Path(args.csv_out))
    print(json.dumps(report.to_dict(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
