# PB — Project Brief

Status: Draft

What is being built, for whom and why. How work is done: [WA](working-agreement.md). Sprint plan: [RM](roadmap.md).

| Section | Topic |
|---|---|
| PB-01 | Purpose |
| PB-02 | Business context |
| PB-03 | Goals and success criteria |
| PB-04 | Scope |
| PB-05 | Data sources |
| PB-06 | Architecture (target) |
| PB-07 | Roles |
| PB-08 | Constraints |
| PB-09 | Risks |
| PB-10 | Open questions |

---

## PB-01 · Purpose
ShopTR Data Platform is a portfolio project. It shows how a data platform for an e-commerce company is built step by step, the way it happens in a real team: business requests, analysis, tickets, code review, bugs, performance work and documentation.

Target readers are hiring managers and interviewers for data engineer roles both in Türkiye and abroad. All project material is in English.

The result should let a reviewer see:
- working pipelines from an OLTP source to reporting tables,
- the reasons behind technical decisions (DL),
- measured performance work (PERF),
- real-world failure handling (WA-04),
- a disciplined workflow (WA).

## PB-02 · Business context
ShopTR is a fictional online marketplace. Customers place orders for products sold by many sellers; orders are paid, shipped, delivered and reviewed.

The business side wants reliable, up-to-date reporting on sales, deliveries, sellers and customer satisfaction, instead of running ad-hoc queries on the production (OLTP) database.

## PB-03 · Goals and success criteria
| # | Goal | Success criterion |
|---|---|---|
| G1 | Reporting does not load the OLTP database | Reports read only from the DWH / reporting layer |
| G2 | Data is fresh | Daily load finishes and reports show the previous day's orders |
| G3 | Loads are safe to rerun | Rerunning a load does not create duplicates (tested) |
| G4 | Numbers are trustworthy | Data quality checks run on every load; known source issues are documented |
| G5 | Multi-currency revenue | Revenue can be reported in TRY, USD and EUR using daily ECB reference rates (DL-002) |
| G6 | Reproducible setup | The platform starts on a clean machine from the repo (Docker, from S05 onward) |
| G7 | Explainable work | Every significant decision is in DL; every performance change has a PERF report |

## PB-04 · Scope
**In scope**
- Loading the Olist dataset into SQL Server as the OLTP source system
- An order simulator that keeps producing new and changed orders
- Daily FX rate ingestion
- Incremental ETL into staging, a dimensional DWH and a reporting layer
- Orchestration, transformation tooling, data quality checks and CI, added sprint by sprint (see RM)

**Out of scope**
- Real customer data or real payments
- Production-grade security, high availability and cost optimisation
- Real-time streaming (unless added later through DL)

## PB-05 · Data sources
| Source | Description | Notes |
|---|---|---|
| Olist dataset | Brazilian e-commerce public dataset: orders, items, payments, reviews, customers, sellers, products, geolocation | Loaded once into SQL Server (OLTP). Known issues are profiled in AN-S01 (e.g. duplicate review IDs). |
| Order simulator | Python process that inserts new orders and updates order statuses in the OLTP database | Makes incremental loading realistic: data keeps changing. |
| Daily FX rates | ECB (European Central Bank) euro foreign exchange reference rates; TRY, USD and BRL rates are derived as cross rates via EUR (DL-002) | Published on TARGET business days only; weekends and TARGET holidays need a fill rule. Used to convert Olist BRL amounts to TRY and to report revenue in TRY, USD and EUR. |

## PB-06 · Architecture (target)
```
OLTP (SQL Server, Olist + simulator)      FX rates source
            │                                    │
            └──────────── incremental ETL ───────┘
                              │
                        stg.  (staging)
                              │
                        dwh.  (dimensional model)
                              │
                        rpt.  (reporting views/tables)
```
The tools around this (Docker, Airflow, dbt, …) are introduced sprint by sprint; see RM. The DWH stays on SQL Server until Sprint 6, moves to PostgreSQL in S07, and gets BigQuery as a second target in S11 ([DL-001](decision-log.md#dl-001--dwh-target-after-s06)).

## PB-07 · Roles
- **Data engineer (project owner):** makes the decisions, writes or reviews all code, approves documents.
- **Business side and reviewer (Claude):** brings business requests, answers as the requester, challenges options, writes AN drafts (WA-06).
- **Coding agent (Claude Code):** writes code in *Agent* mode; every line is reviewed (WA-03).

## PB-08 · Constraints
- Runs on a single local Windows machine; free or developer editions of all tools.
- Python 3.12+, SQL Server 2025 Enterprise Developer Edition (17.0, local).
- Capacity: 8–10 hours per week (see RM-01), in small tasks (1–2 hours) next to other commitments.

## PB-09 · Risks
| Risk | Impact | Mitigation |
|---|---|---|
| Scope grows faster than available time | Sprints slip | Fixed sprint goals; urgent-request rule (WA-04) pushes work out explicitly |
| Olist data is static and historic | Incremental logic is not really exercised | Order simulator produces new and changed rows |
| Too many new tools at once | Shallow understanding | One new tool per sprint; *Tutor* mode for new concepts (WA-03) |

## PB-10 · Open questions
- [x] Is ShopTR a Turkish company (reporting currency TRY) that uses Olist data as if it were its own, or should the brief stay currency-neutral? → Yes: Turkish company, reporting currency TRY (2026-12-08)
- [x] Which reporting currency or currencies are needed? → TRY, USD and EUR (2026-12-07)
- [x] Which FX rate provider should be used? → TCMB daily rates (2026-12-07); superseded by ECB only (DL-002, 2026-12-08)
- [x] Olist amounts are in BRL, and TCMB does not appear to publish a BRL rate. Should the Olist amounts be treated as TRY (ShopTR sells in Türkiye), or converted from BRL with a second rate source? To be verified against the TCMB currency list in AN-S02. → Keep amounts in BRL and convert to TRY with the rate of the order date; BRL→TRY is an ECB cross rate via EUR (2026-12-08)
- [x] Is TCMB still needed next to ECB (official Turkish rate for USD/EUR), or does ECB alone cover TRY, USD and EUR? → ECB alone for now; TCMB may be added later as a second source (DL-002, 2026-12-08)
- [x] Which SQL Server edition and version is installed locally (Developer 2022 assumed)? → SQL Server 2025 (RTM-GDR, 17.0.1155.3) Enterprise Developer Edition, 64-bit (2026-12-08)
- [x] Who is the main reader of the portfolio? → Both: data engineer roles in Türkiye and abroad (2026-12-07)
- [ ] Are any business reports already in mind for the first epic (e.g. daily revenue, delivery delays, seller ranking)?
