# Python Log Analyzer — Streaming CLI POC

A standalone **Python 3.9+ / 3.11+ standard-library-only** vertical-slice POC built to demonstrate the core architecture for a fixed-price log analysis CLI project.

## What This POC Proves (~30% Vertical Slice)
- **Constant-memory streaming:** Reads `.log` / `.txt` files line-by-line rather than loading entire files into RAM.
- **Encoding & malformed-line resilience:** Opens files with `encoding="utf-8", errors="replace"`, counts replacement lines and malformed entries instead of crashing.
- **Structured level & activity counts:** Tracks `INFO`, `WARNING`, `ERROR`, and `CRITICAL` totals plus date and hour histograms.
- **Frequent error ranking:** Aggregates the top recurring `ERROR` / `CRITICAL` messages.
- **Filtering:** Supports repeatable `--level` filters and case-insensitive `--keyword` filtering.
- **Clean exports:** Produces structured **JSON** and **CSV** reports using only Python's standard library (`json`, `csv`, `argparse`, `collections`, `re`).

## Quick Run
```bash
python3 -m unittest discover -s tests -v
python3 demo.py
```

Optional filtered run with exports:
```bash
python3 demo.py \
  --input sample_logs/app_sample.log \
  --level ERROR --level CRITICAL \
  --keyword timeout \
  --json-out /tmp/report.json \
  --csv-out /tmp/report.csv
```

## Full Milestone Scope (Reserved for Client Delivery)
- Client-specific log format patterns (custom regex / Apache / Nginx / JSONL logs)
- Multi-file directory scanning and `.gz` rotated log support
- Extra sample fixture suites and tailored CLI output flags

## Security & Hygiene
- Zero third-party dependencies, zero network calls, zero secrets.
- Verified with synthetic sample logs only.
