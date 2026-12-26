# Python Log Analyzer — Runnable AI Agent / MCP POC

> **Opportunity ID:** `#22` | **Slug:** `python-log-analyzer` | **Created:** `2026-12-26`  
> **Scope:** 25–35% vertical-slice proof of concept using synthetic sample inputs (zero client secrets).

## Overview
Develop a standalone Python 3.11+ command-line application that analyzes .log and .txt files and produces clear, useful reports. Process large files efficiently, handle encoding errors and malformed lines, count INFO, WARNING, ERROR and CRITICAL messages, identify frequent errors, and summarize activity by date and time. Include filters for log level and keywords, summary statistics, and CSV and JSON exports. Use standard libraries where practical, modular code, and robust error handling. Delive

```mermaid
flowchart LR
    A["Input Request"] --> B["Schema Validator"]
    B --> C["Budget-Capped Tool Router"]
    C --> D["Structured JSON Output"]
    C --> E["Fallback / Error Guard"]
```

## Quickstart (Zero External Dependencies)
```bash
python3 -m unittest discover -s tests -v
python3 demo.py
```

## Buyer Assets
- Visual scope & proof card: `DEMO_PREVIEW.html`
- 45-second walkthrough script: `LOOM_SCRIPT.md`
- Detailed boundary spec: `SPEC.md`

## Paid Production Roadmap
- **Milestone 1:** Wire live LLM provider (OpenAI / Gemini / Claude / local) + real API/RAG data source.
- **Milestone 2:** Add auth, rate limits, Docker Compose deploy, full acceptance tests, and handoff video.
