# DL — Decision Log

Dated technical decisions. One entry per significant decision, newest at the bottom. Entries are not edited after the fact: a changed decision gets a new entry that supersedes the old one.

Entry format: **Status** (Accepted | Superseded by DL-xxx) · **Context** · **Options considered** · **Decision** · **Consequences**.

| ID | Date | Decision | Status |
|---|---|---|---|
| DL-001 | 2026-12-07 | DWH moves to PostgreSQL in S07; BigQuery as a second target in S11 | Accepted |
| DL-002 | 2026-12-08 | FX rates from ECB only; Olist amounts stay in BRL and are converted at the order-date rate | Accepted |
| DL-003 | 2026-12-11 | OLTP in its own database `ShopTR_OLTP` (`dbo`); source data kept as-is; data issues handled in the DWH | Accepted |
| DL-004 | 2026-12-13 | OLTP changes are captured with SQL Server CDC on the four tables the simulator writes; source tables stay unchanged | Accepted |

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

---

## DL-003 · OLTP database layout and table rules

**Date:** 2026-12-11 · **Status:** Accepted · **Related:** PB-03 (G1), PB-06, DL-001, DD (DD-I4, DD-I6, DD-I7)

### Context
S01 creates the OLTP source system on SQL Server for the 9 Olist tables. Until S06 the DWH also runs on SQL Server, probably on the same server; in S07 the DWH moves to PostgreSQL while the OLTP stays (DL-001). Reporting must not load the OLTP database (G1). The data profile (DD) found issues in the source, e.g. categories without a translation (DD-I4) and duplicate geolocation rows (DD-I7). The project's learning focus is the DWH / BI side, not cleaning data in the source system.

### Options considered
Database layout:
| Option | For | Against |
|---|---|---|
| Own database for OLTP, DWH in another database | Same split as real systems; S07 moves only the DWH database; the ETL reads from one system and writes to another | One more database to create |
| One database, OLTP in its own schema next to `stg.` / `dwh.` / `rpt.` | Simplest setup | The split exists only in names; S07 must first separate OLTP and DWH |

Foreign key `products.product_category_name` → translation (13 products, 2 categories without translation, DD-I4):
| Option | For | Against |
|---|---|---|
| a. FK, add the missing categories to the translation table | Integrity enforced at the source | Changes source data; load order matters |
| b. No FK, handle missing translations in the DWH | Source kept as-is; the fallback is DWH work | Missing translations are not blocked in OLTP |

### Decision
- **Database:** `ShopTR_OLTP`, schema `dbo`; scripts always use explicit `dbo.` names.
- **Source kept as-is:** OLTP does not fix or reject source data. Data issues are handled in staging / DWH. So: no FK from `products` to the translation table (option b) and no PK on `geolocation` (DD-I7).
- **Names:** tables keep the source names without the `olist_` prefix and `_dataset` suffix; misspelled column names are corrected (`*_lenght` → `*_length`, DD-I6), because the CSV is an export and the system's names should be correct.
- **Nullability:** PK columns are `NOT NULL`; any other column is `NOT NULL` if the source has no nulls in it, otherwise `NULL`.
- **Types:**
  - Fixed-length IDs: `VARCHAR(32)`. All measured at 32 characters; `VARCHAR` avoids the space padding of `CHAR`.
  - Fixed-length codes: `CHAR(n)`. Zip prefix `CHAR(5)`, state `CHAR(2)`.
  - Free text (cities, review texts): `NVARCHAR`, because the source has accented values. Other text: `VARCHAR`.
  - Whole numbers: `SMALLINT` with headroom for small measures and sequence numbers; `INT` where values exceed `SMALLINT` (`product_weight_g`); `TINYINT` only where the domain is small (`review_score`, `payment_installments`).
  - Money: `DECIMAL(9,2)` (BRL, see DL-002).
  - Coordinates: `DECIMAL(9,6)`. The extra digits in the source are float noise.
  - Timestamps: `DATETIME2(0)`. The source has whole seconds only.
- **Scripts:** one file per table in `sql/oltp/tables/`, run in dependency order by `sql/oltp/run_all.sql` (sqlcmd `:r`). The scripts are idempotent: they only create objects that are missing.

### Consequences
- The S03 ETL reads from `ShopTR_OLTP` and writes to a separate DWH database; S07 migrates only the DWH database.
- The DWH must handle source issues: missing translations (fallback such as "Unknown"), geolocation duplicates, and the issues listed in DD.
- The CSV loader maps `*_lenght` to `*_length` and rounds coordinates to 6 decimals.
- The order simulator (S02) writes timestamps with whole seconds and respects the column types above.
- The create-only scripts do not change existing tables: a change to a table needs its own `ALTER` script, or a drop and recreate while the data can still be reloaded.

---

## DL-004 · Change capture in the OLTP

**Date:** 2026-12-13 · **Status:** Accepted · **Related:** AN-S02 (C15, C15.1), DL-003, RM-03 (S03, S06)

### Context
From S02 the order simulator inserts new orders, items, payments and customers, and updates order statuses. The S03 ETL must load only what changed since its last run (watermark). The Olist tables have no last-modified column, and DL-003 keeps the source tables as they are. In real companies the source database usually belongs to an application team, so a data engineer often cannot add columns to it. The local server is SQL Server 2025 Developer Edition; SQL Server Agent is installed but stopped (startup type Manual).

### Options considered
| Option | For | Against |
|---|---|---|
| A. `updated_at` column | Most common pattern; works on every database; readable ("when did it change") | Changes the source tables (departs from DL-003); every writer must set it; a long transaction can commit after the watermark has moved on, so rows are missed; deletes are not seen |
| B. `rowversion` column | Set by SQL Server, cannot be forgotten | Changes the source tables; a number, not a time; deletes are not seen |
| C. Change Tracking | No change to the tables; version numbers follow commit order; sees deletes | Keeps only the net change per row (no intermediate statuses, no old values); less common in practice; needs a primary key |
| D. Change data capture (CDC) | No change to the tables; log-based, widely used (also read by the Debezium SQL Server connector); keeps every change with before and after values; sees deletes | Needs SQL Server Agent; more concepts (LSN, capture and cleanup jobs); SQL Server specific |

### Decision
- Changes are captured with **CDC** (option D).
- CDC is enabled on the tables the simulator writes: `dbo.orders`, `dbo.order_items`, `dbo.order_payments`, `dbo.customers`. All four have a primary key, so net-change functions are available as well. `dbo.geolocation` (no PK, DL-003) is only read and is not tracked.
- The source tables are not changed; DL-003 stays valid.
- SQL Server Agent runs with startup type Automatic.
- CDC is enabled by an idempotent script, `sql/oltp/enable_cdc.sql`.

### Consequences
- No project code reads the transaction log: `sys.sp_cdc_enable_db` and `sys.sp_cdc_enable_table` create the capture and cleanup Agent jobs. The S03 ETL reads changes with the `cdc.fn_cdc_get_all_changes_*` (or `..._net_changes_*`) functions and stores the last LSN as its watermark.
- If Agent stops, changes are not captured and the transaction log cannot be truncated, so it keeps growing. S03 needs a check for this (candidate Type A / B scenario).
- Change data is kept for the retention period (default 3 days). If the ETL does not run within it, the ETL must detect the gap (`sys.fn_cdc_get_min_lsn`) and fall back to a full load.
- CDC only captures changes made after it is enabled; S03 starts with one full load.
- `python -m shoptr.load_oltp --force` deletes and reloads all tables; with CDC enabled this is captured as one delete and one insert per row. After CDC is enabled, a forced reload means the ETL must also do a full reload.
- A column change on a tracked table is not picked up by the existing capture instance; it needs a new capture instance.
- S06 (Docker): the SQL Server container needs `MSSQL_AGENT_ENABLED=true`, and the clean setup must run the enable script. Developer Edition is used, which fits this non-production project.
