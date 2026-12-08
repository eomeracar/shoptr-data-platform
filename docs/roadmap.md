# RM — Roadmap

Status: Draft

The sprint plan for ShopTR Data Platform. Why the platform exists: [PB](project-brief.md). How work is done: [WA](working-agreement.md).

This roadmap is a direction, not a commitment. Each sprint is analysed before it starts (AN-Sxx, WA-06), and the analysis may change its content. Sprints S07–S12 are tentative.

| Section | Topic |
|---|---|
| RM-01 | Cadence |
| RM-02 | Epics |
| RM-03 | Sprint plan |
| RM-04 | Rules |
| RM-05 | Open questions |

---

## RM-01 · Cadence
- 12 sprints, `S01`–`S12`.
- Board mapping (WA-01): **Epic** = month · **Feature** = sprint · **User Story** = day · **Task** = 1–2 hours.
- 1-week sprints, Monday to Sunday, so about 4 sprints per epic and 3 epics in total.
- Calendar: S01 starts on Monday 2026-12-07; S12 ends on Sunday 2027-02-28 if no weeks are skipped. Sprint `Sxx` starts on 2026-12-07 + (xx − 1) weeks.
- Capacity: 8–10 hours per week (weekdays 1–1.5 hours, Saturday about 2 hours including the AN session), so about 5–7 tasks per sprint. Reviewed at the S01 and S02 retros using the number of tasks actually finished.
- Before each sprint: an analysis session that produces AN-Sxx (WA-06). After each sprint: a short retro.

## RM-02 · Epics
| Epic | Sprints | Theme | Outcome |
|---|---|---|---|
| E1 | S01–S04 | Foundations | OLTP source, simulator, incremental ETL and a first DWH on SQL Server |
| E2 | S05–S08 | Platform | Reporting layer, performance work, Docker and orchestration |
| E3 | S09–S12 | Modern data stack | Transformation tooling, data quality, CI and a portfolio-ready finish |

## RM-03 · Sprint plan
Each sprint has at least one Type A or Type B ticket (WA-04). The last column gives candidates; the real ones are chosen in the AN session.

| Sprint | Goal | Main deliverables | Type A / B candidates |
|---|---|---|---|
| S01 | Source system ready | Olist loaded into SQL Server (OLTP); data profile; data dictionary | A: duplicate review IDs in Olist; A: orders with missing delivery dates |
| S02 | Data keeps changing | Order simulator (new orders, status updates); daily FX rate load | A: FX rates missing for weekends/holidays; B: simulator and loader write at the same time |
| S03 | Incremental ETL | OLTP → `stg.` with watermarks; idempotent reruns; load logging | B: kill the ETL mid-run and rerun it; A: late-arriving updates missed by the watermark |
| S04 | First DWH | Star schema in `dwh.` (orders fact; customer, product, seller, date dimensions); SCD for changing dimensions | A: orphan keys between fact and dimensions |
| S05 | Reporting and performance | `rpt.` views for the first business reports; first PERF report | Performance: slow daily revenue report (PERF-001) |
| S06 | Docker | SQL Server and the ETL run with Docker Compose; setup from a clean machine | A: port 1433 already in use |
| S07 | DWH on PostgreSQL | Migrate `dwh.` / `rpt.` from SQL Server to PostgreSQL in Docker (DL-001); reconciliation check (row counts, totals) | B: migration rerun leaves partial data |
| S08 | Orchestration | Airflow DAGs for the daily load; retries and alerts | B: start the same DAG run twice |
| S09 | Transformations as code | dbt models for `dwh.` / `rpt.`; documentation and lineage | A: model and source schema drift |
| S10 | Data quality and CI | Data tests on every load; GitHub Actions running ruff and pytest | B: a bad FX file fails quality checks without breaking reports |
| S11 | Cloud target and business output | Run the dbt models against BigQuery as a second target (DL-001), within the free tier; dashboard on the reporting layer if time allows | A: SQL that behaves differently on PostgreSQL and BigQuery |
| S12 | Portfolio finish | End-to-end demo, architecture diagram, README polish, lessons learned | Chosen in AN-S12 |

## RM-04 · Rules
- No sprint starts without an **Approved** AN document (WA-06).
- One new major tool per sprint at most.
- Moving a sprint goal is allowed, but it is written down: in the retro, and in DL if it changes the architecture.
- Urgent requests follow WA-04: the lowest-priority planned task moves to the next sprint.

## RM-05 · Open questions
- [x] How long is a sprint? → 1 week (2026-12-07)
- [x] What is the start date of S01? → Monday 2026-12-07 (2026-12-07)
- [x] Are there weeks with no project work (e.g. the New Year week S04, 2026-12-28 – 2027-01-03, exams, job)? Skipped weeks shift the later sprints. → None planned; no sprint is skipped (2026-12-08)
- [x] How many hours per week go into the project? → 8–10 hours, reviewed after S02 (2026-12-07)
- [x] Where does the DWH move after S06? → PostgreSQL in S07; BigQuery as a second target in S11 (DL-001, 2026-12-07)
- [x] Should the platform move to a cloud provider? → No full move; only BigQuery as a second DWH target in S11 (DL-001, 2026-12-07)
- [ ] Which BI tool for S11 (Power BI, Metabase, Superset), or is a dashboard out of scope?
- [ ] Are there tools that must be in the portfolio for target job postings (e.g. Spark, Kafka) that this plan is missing?
