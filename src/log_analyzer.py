"""Streaming log analyzer vertical-slice POC (Python 3.9+ / 3.11+ stdlib only)."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

VALID_LEVELS: Tuple[str, ...] = ("INFO", "WARNING", "ERROR", "CRITICAL")
_LEVEL_ALIASES: Dict[str, str] = {
    "INFO": "INFO",
    "WARN": "WARNING",
    "WARNING": "WARNING",
    "ERROR": "ERROR",
    "ERR": "ERROR",
    "CRITICAL": "CRITICAL",
    "FATAL": "CRITICAL",
}

# Supports:
#   2026-12-24 10:15:02 INFO Service started
#   2026-12-24T10:15:02Z [ERROR] Timeout contacting DB
#   2026-12-24 10:15:02,123 - WARNING - Slow query
_LOG_LINE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})[T ](?P<time>\d{2}:\d{2}:\d{2})"
    r"(?:[.,]\d+)?(?:Z|[+-]\d{2}:?\d{2})?\s*[-|]?\s*"
    r"\[?(?P<level>INFO|WARN|WARNING|ERROR|ERR|CRITICAL|FATAL)\]?\s*[-|:]?\s*"
    r"(?P<message>.+?)\s*$",
    re.IGNORECASE,
)


@dataclass
class LogEntry:
    date: str
    hour: str
    timestamp: str
    level: str
    message: str


@dataclass
class AnalysisReport:
    source: str
    total_lines: int = 0
    blank_lines: int = 0
    parsed_lines: int = 0
    matched_lines: int = 0
    malformed_lines: int = 0
    encoding_replacement_lines: int = 0
    level_counts: Dict[str, int] = field(
        default_factory=lambda: {lvl: 0 for lvl in VALID_LEVELS}
    )
    top_errors: List[Dict[str, object]] = field(default_factory=list)
    activity_by_date: Dict[str, int] = field(default_factory=dict)
    activity_by_hour: Dict[str, int] = field(default_factory=dict)
    filters: Dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        return {
            "source": self.source,
            "total_lines": self.total_lines,
            "blank_lines": self.blank_lines,
            "parsed_lines": self.parsed_lines,
            "matched_lines": self.matched_lines,
            "malformed_lines": self.malformed_lines,
            "encoding_replacement_lines": self.encoding_replacement_lines,
            "level_counts": dict(self.level_counts),
            "top_errors": list(self.top_errors),
            "activity_by_date": dict(sorted(self.activity_by_date.items())),
            "activity_by_hour": dict(sorted(self.activity_by_hour.items())),
            "filters": dict(self.filters),
        }


def parse_line(raw_line: str) -> Optional[LogEntry]:
    """Parse one log line into a structured LogEntry, or return None if malformed."""
    match = _LOG_LINE_RE.match(raw_line.strip())
    if not match:
        return None
    raw_level = match.group("level").upper()
    level = _LEVEL_ALIASES.get(raw_level)
    if level is None:
        return None
    date_part = match.group("date")
    time_part = match.group("time")
    return LogEntry(
        date=date_part,
        hour=time_part[:2],
        timestamp=f"{date_part} {time_part}",
        level=level,
        message=match.group("message").strip(),
    )


def _normalize_levels(levels: Optional[Sequence[str]]) -> Optional[Set[str]]:
    if not levels:
        return None
    normalized: Set[str] = set()
    for item in levels:
        key = item.strip().upper()
        if not key:
            continue
        mapped = _LEVEL_ALIASES.get(key)
        if mapped is None:
            raise ValueError(f"Unsupported log level: {item!r}")
        normalized.add(mapped)
    return normalized or None


def analyze_lines(
    lines: Iterable[str],
    source: str = "<stream>",
    levels: Optional[Sequence[str]] = None,
    keyword: Optional[str] = None,
    top_n_errors: int = 5,
) -> AnalysisReport:
    """Analyze an iterable of log lines in constant memory (except unique error/date counters)."""
    level_filter = _normalize_levels(levels)
    keyword_norm = keyword.strip().lower() if keyword else None

    report = AnalysisReport(
        source=source,
        filters={
            "levels": sorted(level_filter) if level_filter else None,
            "keyword": keyword_norm,
            "top_n_errors": top_n_errors,
        },
    )
    error_counter: Counter[str] = Counter()
    date_counter: Counter[str] = Counter()
    hour_counter: Counter[str] = Counter()

    for raw_line in lines:
        report.total_lines += 1
        if "\ufffd" in raw_line:
            report.encoding_replacement_lines += 1
        if not raw_line.strip():
            report.blank_lines += 1
            continue
        entry = parse_line(raw_line)
        if entry is None:
            report.malformed_lines += 1
            continue
        report.parsed_lines += 1

        if level_filter is not None and entry.level not in level_filter:
            continue
        if keyword_norm is not None and keyword_norm not in entry.message.lower():
            continue

        report.matched_lines += 1
        report.level_counts[entry.level] = report.level_counts.get(entry.level, 0) + 1
        date_counter[entry.date] += 1
        hour_counter[entry.hour] += 1
        if entry.level in ("ERROR", "CRITICAL"):
            error_counter[entry.message] += 1

    report.top_errors = [
        {"message": msg, "count": count}
        for msg, count in error_counter.most_common(max(1, top_n_errors))
    ]
    report.activity_by_date = dict(sorted(date_counter.items()))
    report.activity_by_hour = dict(sorted(hour_counter.items()))
    return report


def analyze_file(
    file_path: Path,
    levels: Optional[Sequence[str]] = None,
    keyword: Optional[str] = None,
    top_n_errors: int = 5,
) -> AnalysisReport:
    """Stream a .log/.txt file line-by-line with encoding replacement resilience."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Log file not found: {path}")
    if not path.is_file():
        raise ValueError(f"Expected a file path, got: {path}")

    with path.open("r", encoding="utf-8", errors="replace") as handle:
        return analyze_lines(
            handle,
            source=str(path.name),
            levels=levels,
            keyword=keyword,
            top_n_errors=top_n_errors,
        )


def export_json(report: AnalysisReport, output_path: Path) -> Path:
    """Write structured JSON summary report to output_path."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def export_csv(report: AnalysisReport, output_path: Path) -> Path:
    """Write summary metrics, level counts, date/hour activity, and top errors as CSV."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["section", "key", "value"])
        writer.writerow(["summary", "source", report.source])
        writer.writerow(["summary", "total_lines", report.total_lines])
        writer.writerow(["summary", "blank_lines", report.blank_lines])
        writer.writerow(["summary", "parsed_lines", report.parsed_lines])
        writer.writerow(["summary", "matched_lines", report.matched_lines])
        writer.writerow(["summary", "malformed_lines", report.malformed_lines])
        writer.writerow(["summary", "encoding_replacement_lines", report.encoding_replacement_lines])
        for level in VALID_LEVELS:
            writer.writerow(["level_count", level, report.level_counts.get(level, 0)])
        for date_key, count in sorted(report.activity_by_date.items()):
            writer.writerow(["activity_by_date", date_key, count])
        for hour_key, count in sorted(report.activity_by_hour.items()):
            writer.writerow(["activity_by_hour", hour_key, count])
        for item in report.top_errors:
            writer.writerow(["top_error", item["message"], item["count"]])
    return path
