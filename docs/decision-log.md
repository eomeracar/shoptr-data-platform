# DL — Decision Log

Dated technical decisions. One entry per significant decision, newest at the bottom. Entries are not edited after the fact: a changed decision gets a new entry that supersedes the old one.

Entry format: **Status** (Accepted | Superseded by DL-xxx) · **Context** · **Options considered** · **Decision** · **Consequences**.

| ID | Date | Decision | Status |
|---|---|---|---|
| DL-001 | 2026-12-07 | DWH moves to PostgreSQL in S07; BigQuery as a second target in S11 | Accepted |
| DL-002 | 2026-12-08 | FX rates from ECB only; Olist amounts stay in BRL and are converted at the order-date rate | Accepted |

---

## DL-001 · DWH target after S06

**Date:** 2026-12-07 · **Status:** Accepted · **Related:** PB-03, RM-03 (S07, S11)

### Context
The DWH runs on SQL Server until S06. The portfolio targets data engineer roles in Türkiye and abroad (PB-01). In Türkiye, SQL Server and PostgreSQL are common; abroad, cloud warehouses (Snowflake, BigQuery) are common. The project runs on a single local machine with no budget (PB-08).

### Options considered
| Option | For | Against |
|---|---|---|
| PostgreSQL (local, Docker) | Free; widely used; strong dbt and Airflow support; fits the S06 Docker setup; the migration itself is portfolio material | No cloud experience |
| Snowflake | Most requested cloud warehouse abroad; good dbt support | Paid after the trial; cost risk for a project that stays online for months |
| BigQuery | Serverless; free tier covers this data volume; good dbt support | Requires Google Cloud; separate from the Azure ecosystem |
| Azure (Fabric / Synapse) | Same ecosystem as Azure Boards and SQL Server; familiar T-SQL | Paid; heavy setup; least new learning |
| Stay on SQL Server | No migration work | One database engine only; less breadth in the portfolio |

### Decision
- **S07:** migrate the DWH from SQL Server to **PostgreSQL**, running in Docker.
- **S11:** run the same dbt models against **BigQuery** (free tier) as a second target.
- The OLTP source stays on SQL Server.

### Consequences
- The portfolio covers three engines: SQL Server (OLTP), PostgreSQL (DWH) and BigQuery (cloud).
- SQL written for the DWH before S07 must be ported; S07 includes a migration and reconciliation check (row counts and totals match).
- dbt (S09) is set up with PostgreSQL first; models should avoid engine-specific SQL where possible so that S11 stays small.
- Performance reports use `EXPLAIN ANALYZE` on PostgreSQL from S07 onward (WA-05).
- BigQuery must stay within the free tier; S11 includes a cost check.

---

## DL-002 · FX rate source and BRL handling

**Date:** 2026-12-08 · **Status:** Accepted · **Related:** PB-03 (G5), PB-10, RM-03 (S02)

### Context
ShopTR is a Turkish company with reporting currency TRY; revenue must also be reported in USD and EUR (PB-10). The source data (Olist, 2016–2018) is priced in BRL. The earlier choice of TCMB daily rates (PB-10, 2026-12-07) does not cover BRL: the TCMB indicative rate list has no BRL rate. For scale: an average Olist order is about 155 BRL; 1 BRL was roughly 1.1–1.6 TRY in 2016–2018 and about 9 TRY in December 2026.

### Options considered
| Option | For | Against |
|---|---|---|
| A. Treat BRL amounts as TRY | No FX work for sales amounts | Amounts are unrealistic; no real currency conversion in the platform |
| B. Keep BRL, convert at the order-date rate | Historically correct; exercises a date-based FX join and gap filling | Needs a BRL rate source |
| C. Convert at today's rate | Amounts look like today's prices | Applies a 2026 rate to 2017 orders; financially wrong |

Rate source for option B:
| Option | For | Against |
|---|---|---|
| ECB only | One source and one loader; publishes TRY, USD and BRL against EUR, so all cross rates are consistent; full history as one file | ECB reference (mid) rates, not the official Turkish rate |
| TCMB for USD/EUR + ECB for BRL | Official Turkish rate where available; shows multi-source integration | Two loaders and formats; cross rates from two sources do not reconcile exactly |

### Decision
- Olist amounts stay in **BRL** in the source and staging layers and are converted at the rate of the **order date** (option B).
- **ECB** euro reference rates are the only FX source for now. Rates to TRY are cross rates via EUR, e.g. BRL→TRY = (TRY per EUR) ÷ (BRL per EUR).
- This supersedes the TCMB choice recorded in PB-10 on 2026-12-07.

### Consequences
- S02 loads the ECB history once and then daily rates incrementally.
- ECB does not publish on weekends and TARGET holidays; the last published rate is carried forward to those dates.
- The rate table carries a `source` column so that TCMB can be added later as a second source without a redesign.
- Reported amounts use mid rates, not official TCMB rates; this is stated in the report documentation.
