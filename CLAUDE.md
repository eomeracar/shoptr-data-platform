# CLAUDE.md — rules for the coding agent

## Project
ShopTR Data Platform: a portfolio data engineering project for a fictional e-commerce company.
Source system: the Olist dataset loaded into SQL Server (OLTP), plus an order simulator and daily FX rates.
The platform grows sprint by sprint (incremental ETL → DWH → Docker → Airflow → dbt → …). See `docs/README.md`.

## Always follow
- `docs/working-agreement.md` (WA). Especially WA-01 (tickets), WA-02 (Git), WA-03 (AI rules).

## Hard rules
- **Never read, list or modify anything under `_private/`.**
- Never read or print `.env`; use `.env.example` for variable names.
- Keep changes small: one task, one focused change.
- Every behavior change comes with at least one test.
- Do not commit; propose changes and let me review them.

## Open questions
- Questions I cannot decide go into the relevant doc under an "Open questions" heading as `- [ ]` items (format: `docs/README.md`).
- When a hook surfaces open questions, mention them to the user; when the user answers, tick the item and record the answer.

## Stack (current)
- Python 3.12+, `pyodbc` / `SQLAlchemy`, `pandas`, `pytest`, `ruff`
- Microsoft SQL Server (OLTP and, until Sprint 6, DWH)

## Python conventions
- Type hints and short docstrings on all functions.
- Small functions; no logic at module import time; configuration from environment variables.
- Logging through the `logging` module, not `print`.

## SQL conventions
- Set-based logic; no cursors or row-by-row loops unless justified in a comment.
- No `SELECT *` in production code.
- Filters must be SARGable (no functions on indexed columns in `WHERE`).
- Explicit column lists in `INSERT`; explicit schema names (`stg.`, `dwh.`, `rpt.`).

## Folder layout
```
src/      Python code
sql/      DDL and SQL scripts
tests/    pytest tests
docs/     public documentation (WA, PB, RM, AN, DL, PERF)
data/     local data files (git-ignored)
```
