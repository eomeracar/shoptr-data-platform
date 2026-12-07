# DL — Decision Log

Dated technical decisions. One entry per significant decision, newest at the bottom. Entries are not edited after the fact: a changed decision gets a new entry that supersedes the old one.

Entry format: **Status** (Accepted | Superseded by DL-xxx) · **Context** · **Options considered** · **Decision** · **Consequences**.

| ID | Date | Decision | Status |
|---|---|---|---|
| DL-001 | 2026-12-07 | DWH moves to PostgreSQL in S07; BigQuery as a second target in S11 | Accepted |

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
