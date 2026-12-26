"""Unit tests for the Python Log Analyzer POC (stdlib unittest)."""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.log_analyzer import (  # noqa: E402
    analyze_file,
    analyze_lines,
    export_csv,
    export_json,
    parse_line,
)


class TestPythonLogAnalyzerPOC(unittest.TestCase):
    def test_parse_line_variants(self) -> None:
        entry1 = parse_line("2026-12-24 09:00:01 INFO Service boot completed")
        self.assertIsNotNone(entry1)
        assert entry1 is not None
        self.assertEqual(entry1.level, "INFO")
        self.assertEqual(entry1.date, "2026-12-24")
        self.assertEqual(entry1.hour, "09")

        entry2 = parse_line("2026-12-24T09:12:44Z [WARN] Slow query detected")
        self.assertIsNotNone(entry2)
        assert entry2 is not None
        self.assertEqual(entry2.level, "WARNING")
        self.assertEqual(entry2.message, "Slow query detected")

        self.assertIsNone(parse_line("corrupted line without date"))

    def test_sample_file_counts_and_malformed_lines(self) -> None:
        report = analyze_file(ROOT / "sample_logs" / "app_sample.log", top_n_errors=3)
        self.assertEqual(report.total_lines, 10)
        self.assertEqual(report.parsed_lines, 9)
        self.assertEqual(report.malformed_lines, 1)
        self.assertEqual(report.level_counts["INFO"], 3)
        self.assertEqual(report.level_counts["WARNING"], 1)
        self.assertEqual(report.level_counts["ERROR"], 4)
        self.assertEqual(report.level_counts["CRITICAL"], 1)
        self.assertEqual(report.activity_by_date, {"2026-12-24": 6, "2026-12-25": 3})

    def test_frequent_error_ranking(self) -> None:
        report = analyze_file(ROOT / "sample_logs" / "app_sample.log", top_n_errors=2)
        self.assertEqual(len(report.top_errors), 2)
        self.assertEqual(
            report.top_errors[0],
            {"message": "Database connection timeout on primary", "count": 3},
        )

    def test_invalid_utf8_bytes_handled_safely(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_log = Path(tmp) / "bad_encoding.log"
            bad_log.write_bytes(
                b"2026-12-25 12:00:00 ERROR Bad byte \xff\xfe in payload\n"
                b"2026-12-25 12:01:00 INFO Recovered cleanly\n"
            )
            report = analyze_file(bad_log)
            self.assertEqual(report.parsed_lines, 2)
            self.assertEqual(report.encoding_replacement_lines, 1)
            self.assertEqual(report.level_counts["ERROR"], 1)

    def test_level_and_keyword_filters(self) -> None:
        lines = [
            "2026-12-25 10:00:00 INFO Timeout check passed",
            "2026-12-25 10:05:00 ERROR Database timeout occurred",
            "2026-12-25 10:06:00 ERROR Payment declined",
        ]
        report = analyze_lines(lines, levels=["ERROR"], keyword="timeout")
        self.assertEqual(report.parsed_lines, 3)
        self.assertEqual(report.matched_lines, 1)
        self.assertEqual(report.level_counts["INFO"], 0)
        self.assertEqual(report.level_counts["ERROR"], 1)

    def test_invalid_level_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            analyze_lines(["2026-12-25 10:00:00 INFO ok"], levels=["UNKNOWN"])

    def test_json_and_csv_exports(self) -> None:
        report = analyze_file(ROOT / "sample_logs" / "app_sample.log")
        with tempfile.TemporaryDirectory() as tmp:
            json_path = export_json(report, Path(tmp) / "report.json")
            csv_path = export_csv(report, Path(tmp) / "report.csv")

            loaded = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(loaded["malformed_lines"], 1)
            self.assertEqual(loaded["level_counts"]["ERROR"], 4)

            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.reader(handle))
            self.assertEqual(rows[0], ["section", "key", "value"])
            self.assertIn(["level_count", "ERROR", "4"], rows)
            self.assertIn(["summary", "malformed_lines", "1"], rows)


if __name__ == "__main__":
    unittest.main()
