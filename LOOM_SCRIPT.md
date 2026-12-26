# 45-Second Loom Walkthrough Script — Python Log Analyzer POC

1. **(0:00–0:10) Hook:** "I read your brief for a standalone Python 3.11+ CLI log analyzer, so I built a quick stdlib-only streaming POC to show the exact structure before we start."
2. **(0:10–0:25) Demo Run:** Run `python3 demo.py` on `sample_logs/app_sample.log` — point out constant-memory streaming, `malformed_lines: 1`, `INFO/WARNING/ERROR/CRITICAL` counts, top recurring error ranking, and date/hour histograms.
3. **(0:25–0:35) Tests & Filters:** Run `python3 -m unittest discover -s tests -v` (7/7 passing) highlighting bad UTF-8 byte resilience, level/keyword filters, and JSON/CSV export.
4. **(0:35–0:45) Close:** "Share 3–5 sample lines from your real log format and typical file size — I'll tailor the parser, tests, and README within 2 days for the $100 milestone."
