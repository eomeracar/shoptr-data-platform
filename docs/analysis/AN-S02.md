# AN-S02 — Order simulator and FX rates

Status: Draft

Sprint: S02 (2026-12-14 – 2026-12-20). Process: [WA-06](../working-agreement.md). Session: 2026-12-13 (in progress).

---

## 1. Business request
- **Product:** "We need a continuous, realistic order flow for testing." The Olist data stops in 2018; the incremental ETL in S03 needs new and changing orders.
- **Finance:** "FX rates should arrive every morning." ShopTR reports in TRY; Olist amounts are in BRL and are converted at the order-date rate (DL-002).

## 2. Requirements
**Functional**
- The simulator inserts about 500 new orders per day into `ShopTR_OLTP` (orders, items, payments).
- The simulator moves existing orders through the status flow (approved → shipped → delivered / canceled).
- Daily ECB euro reference rates (TRY, USD, BRL) land in `fx_rates`; every calendar day has a rate.

**Non-functional**
- Simulator runs every 15 minutes, FX load daily at 07:00 (cron), unattended, with log files.
- pytest runs on every PR (GitHub Actions).

## 3. Data analysis
- **Sources:** OLTP tables as in [DD](../data_dictionary.md); ECB euro foreign exchange reference rates (DL-002).
- **Profiles run in the session (2026-12-13, `ShopTR_OLTP`):** payment totals vs items + freight (B10), order statuses and filled timestamps (C13), step durations and late deliveries (C14), steps out of order (C14.1), reviews by lateness (B12). Results are in the decisions below.
- **Known points:**
  - `orders` has no last-modified column, so status updates leave no trace for a watermark (C15: CDC).
  - ECB publishes on TARGET business days only, around 16:00 CET, so a 07:00 job cannot get the same day's rate (D18).
  - New data issues found: DD-I10 (payment differences), DD-I11 (canceled after shipping), DD-I12 (steps out of order).

## 4. Options considered
| # | Topic | Options | Chosen |
|---|---|---|---|
| A1 | FX source | (a) ECB only · (b) TCMB + ECB · (c) change DL-002 | (a) |
| A2 | Capacity (board plans ~8 h per weekday; RM-01 says 8–10 h per week) | Cut scope · keep plan | Keep plan |
| A3 | RM-04 "one new major tool per sprint" (S02 adds Faker, ECB/requests, GitHub Actions, WSL/cron; Faker later removed, B8.1) | (a) exception for S02 · (b) loosen rule · (c) remove rule | (a) |
| A4 | "Query Store analysis" in the S02 definition of done | (a) part of the fast_executemany PERF report · (b) separate task · (c) drop, move to S05 | (c) |
| A5 | DB tests in CI (no SQL Server in GitHub Actions) | (a) mark and skip · (b) SQL Server container in Actions | (a) |
| B6 | Orders per simulator run | (a) fixed · (b) random · (c) by hour of day | (b) |
| B6.1 | Randomness | `randint(2, 8)` · Poisson | Poisson |
| B6.2 | Configuration | env var · CLI · both | Both |
| B7 | Simulator IDs and the Type B scenario | (a) `uuid4().hex`, no real collision · (b) sequential MAX+1, real collision · (c) `uuid4().hex` and change the Type B scenario: (i) lost status update between two simulator runs, (ii) simulator and loader write at the same time | (c)(i) |
| B8 | New vs returning customers | Rate: real Olist rate (~3 %) · business choice. Address: (a) from existing `geolocation` values · (b) fully from Faker `pt_BR` · (c) mostly existing, a small share from Faker (like DD-I8) | Business choice 30 %; (a) |
| B9 | Products, sellers, prices | Pair: (a) random product and random seller · (b) a (product, seller) pair already sold together in `order_items`. Price: (a) a past price as is · (b) a past price ± a small random change · (c) past price scaled to 2026 | Pair (b); price (b) |
| B9.1 | Items per order | Fixed 1 · random 1–3 · Olist distribution | Olist distribution |
| B10 | Payment total vs items + freight | (a) always equal · (b) random small differences like Olist · (c) equal, plus installment interest on long installments | (c) |
| B11 | Date gap after 2018 | (a) real time (`now()`), accept the gap · (b) simulated time continuing from 2018 · (c) real time, and the reports show the Olist period separately | (a); report handling decided in S05 |
| B12 | Reviews for delivered orders | (a) out of scope · (b) a score sampled from Olist, lower for late deliveries | (a) for S02; revisit in AN-S03 |
| C13 | Status flow and invalid transitions | Statuses: (a) the four on the board · (b) the full Olist flow. Cancel after `shipped`: (i) not allowed; the Olist cases become a data issue · (ii) allowed, like Olist | (b); (i) |
| C14 | Status timing | Durations: (a) sampled from Olist · (b) fixed. Speed: (i) speed factor, default real time · (ii) real time only, tests with an injected clock | (a); (i) |
| C15 | Change tracking for `orders` | `updated_at` column · `rowversion` · Change Tracking · CDC | CDC (first chose `updated_at`, changed in the same session) |
| D16 | Location of `fx_rates` | (a) `ShopTR_OLTP.dbo` · (b) a separate schema in the OLTP database · (c) create the DWH database now, `stg.fx_rates` | (c), database `ShopTR_DWH` |
| D16.1 | `stg.fx_rates` layout | Wide (one column per currency, like the ECB file) · long (one row per day and currency); `is_filled` flag or derived from `published_date` | Long; no `is_filled` |
| D17 | FX history start | (a) 2016-01-01 · (b) all ECB history from 1999 · (c) one week before the first Olist order | (a) |
| D18 | 07:00 job before ECB publishes (~16:00 CET) | (a) write today with yesterday's rate, correct it later · (b) write up to yesterday only · (c) run at 18:30 | (b) |
| D19 | Cross rates (e.g. BRL→TRY) | (a) not stored; calculated in the DWH · (b) stored in `stg.fx_rates` | (a) |
| E20 | WSL to SQL Server on Windows | (a) WSL mirrored networking (`localhost`) · (b) default NAT (Windows host IP + firewall rule) · Windows Task Scheduler instead of cron | (a) |
| E21 | Log files | Writer: (a) Python logs to stderr, cron redirects to a file · (b) Python `FileHandler`. Rotation: (a) `logrotate` · (b) `TimedRotatingFileHandler` | Writer (a); rotation (a); `logs/` |

## 5. Decision
Decisions made on 2026-12-13:
- **A1:** ECB only; DL-002 stays valid (no new DL entry). The Thursday task becomes "Fetch daily ECB euro reference rates (TRY, USD, BRL)"; no API key needed.
- **A2:** The board plan stays as it is. If the work falls behind, scope is discussed then (no fixed mid-sprint checkpoint).
- **A3:** S02 is an exception to RM-04; noted in the S02 retro.
- **A4:** "Query Store analysis" is removed from the S02 definition of done and moves to S05. The fast_executemany comparison (carried over from S01) is still done, measured in Python (`time.perf_counter()`).
- **A5:** Tests that need SQL Server get `@pytest.mark.db`; CI runs `pytest -m "not db"`.
- **B6:** Orders per run follow a Poisson distribution with mean `SHOPTR_SIM_ORDERS_MEAN` (default 5; 96 runs/day ≈ 500 orders). Uses `numpy` (`np.random.default_rng(seed)` for tests). Configuration precedence: CLI `--orders-mean` > env var > default. The function is designed so an hour-of-day weight can be added later (option c, possibly S05).
- **B7:** New IDs use `uuid4().hex` (32-char hex, same format as Olist), so parallel runs cannot collide on IDs. The Saturday Type B scenario becomes a **lost status update**: two runs read the same old status and the last write wins. The Wednesday status-update task adds no concurrency protection on purpose, so the scenario can be triggered; the fix (e.g. optimistic `WHERE order_status = <old>` with a row-count check, `UPDLOCK` or `rowversion`) is chosen in the Type B ticket. Simulator and loader writing at the same time (ii) is left out; its realistic form (ETL reads while the simulator writes) belongs to S03.
- **B8:** Every simulated order inserts a new `customers` row (Olist has one `customer_id` per order). 30 % of orders come from returning customers (existing `customer_unique_id` and their existing address); rate set by `SHOPTR_SIM_RETURNING_RATE` (default 0.30), a business choice, not the Olist rate. New customers get a new `customer_unique_id`; zip prefix, city and state are taken from existing `geolocation` values, so every new address has a geolocation match.
- **B8.1:** Faker leaves S02: the `customers` table has no name, e-mail or street fields, and IDs come from `uuid4().hex`. It may return if personal-data fields are added later (e.g. PII masking). The A3 exception now covers three new tools.
- **B9:** Each item picks a (product, seller) pair that was already sold together in `order_items`. Price and freight start from a past value of that pair, plus a small random change (e.g. ±10 %), so prices change over time (useful for SCD in S04). Not scaled to 2026 prices, to keep FX conversion (DL-002) separate.
- **B9.1:** The number of items per order is sampled from the Olist distribution (items per order in `order_items`; most orders have one). As in Olist, there is no quantity column: each unit is its own row, numbered by `order_item_id` 1, 2, 3 …
- **B10:** The payment total equals items + freight, except that long credit-card installments add interest at the rate seen in Olist. Profile (2026-12-13, 98,665 orders with items and payments): 99.4 % equal; 316 differ by ≤ 0.05 BRL (rounding); 241 pay more; 19 pay less. In single-payment credit-card orders the average difference grows with installments (≈ 0 at 1–2, ≈ 3 BRL at 11–12, 4–20 BRL at 20–24), which suggests installment interest. This is an inference from the data; Olist does not document it.
- **B10.2:** Payment type and installment count are sampled from the Olist distribution.
- **B10.3:** Some orders are split into several payments (e.g. voucher + card) at the Olist rate; the split payments still follow the B10 total rule.
- **B10.4:** The payment difference is added to DD as data issue DD-I10, in a separate small docs change (not part of this AN).
- **B11:** The simulator uses real time; the gap between the end of Olist (2018) and 2026 is accepted. With real time, the order time and the time a row is written are the same, which keeps the S03 watermark simple. How reports show the gap is decided in S05.
- **B12:** No reviews in S02. Adding them later is planned on purpose, to practise extending the simulator and CDC after the fact. Input for AN-S03 (profile 2026-12-13): delivered on time 88,644 orders, average score 4.29, 9 % scores 1–2; late 7,826 orders, average 2.57, 53 % scores 1–2; survey sent about 6 h after delivery (median), answered about 1.7 days later. Adding reviews also means enabling CDC on `dbo.order_reviews`.
- **C13:** The simulator uses the full Olist flow: `created → approved → invoiced → processing → shipped → delivered`; `canceled` and `unavailable` are allowed from `created`, `approved`, `invoiced` or `processing` only. Invalid: moving backwards, skipping a step, and any change out of `delivered`, `canceled` or `unavailable`. `invoiced` and `processing` have no timestamp column, so only CDC (C15) shows these steps. Profile (2026-12-13): delivered 96,478 · shipped 1,107 · canceled 625 · unavailable 609 · invoiced 314 · processing 301 · created 5 · approved 2. In Olist, 75 canceled orders have a carrier date and 6 a customer delivery date; the simulator does not copy this. These orders are recorded in DD as data issue DD-I11 and handled in the DWH.
- **C14:** Step durations, the estimated delivery date and the cancel rate are sampled from Olist. Profile of delivered orders (2026-12-13, medians): purchase → approval 0.35 h; approval → carrier 1.8 days; carrier → customer 7.1 days (p90 18.9); estimated delivery 24 days after purchase; 8 % delivered late; canceled + unavailable 1.2 % of all orders. Late deliveries come from sampling the estimate and the real duration separately. A speed factor `SHOPTR_SIM_SPEED` (default 1 = real time; e.g. 96 makes one 15-minute run count as one day) speeds up the flow for tests, the demo and the Type B scenario; timestamps are still the real time of writing (B11). Side finding (C14.1): 1,373 delivered orders have steps out of order: 1,350 carrier date before approval, 23 customer delivery before carrier date; recorded in DD as DD-I12.
- **C15:** Changes in the OLTP are captured with SQL Server **CDC**, so S03 can load incrementally with an LSN watermark. Reasons: the source tables stay as they are (DL-003 holds); log-based CDC is widely used (it is also what the Debezium SQL Server connector reads); it keeps every intermediate change with before and after values, similar to a trigger-based audit trail, which I have hands-on experience with. Considered: `updated_at` (most common, but changes the source table), `rowversion`, Change Tracking (no table change, but more niche and keeps only the net change). Needs SQL Server Agent (installed, currently stopped and set to Manual; must be set to Automatic): if Agent stops, changes are not captured and the transaction log keeps growing. No code reads the log; `sys.sp_cdc_enable_db` / `sys.sp_cdc_enable_table` create the capture and cleanup jobs. Recorded as DL-004. Done on Tuesday, before the Wednesday status updates. In S06 (Docker) the container needs `MSSQL_AGENT_ENABLED=true` and the same enable script; Developer edition is fine for this non-production project.
- **C15.1:** CDC is enabled on the four tables the simulator writes: `orders`, `order_items`, `order_payments`, `customers` (all have a primary key, so net-change functions are available too). CDC itself does not need a primary key; `geolocation` (no PK, DL-003) is only read by the simulator and is not tracked.
- **D16:** FX rates are external data, so they do not go into the OLTP (same reasoning as DL-004). The DWH database `ShopTR_DWH` is created in S02 instead of S03 (DL-003 already plans a separate DWH database), and the rates land in `stg.fx_rates`. In S07 the table moves to PostgreSQL with the rest of the DWH.
- **D16.1:** `stg.fx_rates` is in long format: `rate_date DATE` (every calendar day), `currency_code CHAR(3)` (`TRY`, `USD`, `BRL`), `rate_per_eur DECIMAL(18,6)` (units per 1 EUR, as published), `source VARCHAR(10)` (`ECB`, DL-002), `published_date DATE` (the ECB date the value comes from), `loaded_at DATETIME2(0)`. Primary key (`rate_date`, `currency_code`, `source`). A row is filled when `published_date <> rate_date`, so there is no separate `is_filled` column. Cross rates are not stored here (see open questions). EUR is 1 by definition and is not stored.
- **D17:** As in DL-002, the ECB history is loaded once and then daily rates are added. History starts on `SHOPTR_FX_START_DATE` (default 2016-01-01): it covers all Olist orders (first order September 2016) and leaves room before the first order, so the fill rule always finds an earlier published rate.
- **D18:** Finance (requester) reviews yesterday's sales each morning, so the 07:00 job fills every day up to and including yesterday: the published rate on ECB business days, the last published rate on weekends and TARGET holidays. Today's row is not written. A row, once written, never changes, which keeps S03/S04 simple. The job is idempotent: a second run on the same day changes nothing, and after missed days it fills all missing days up to yesterday.
- **D19:** `stg.fx_rates` keeps only what ECB publishes. Cross rates (BRL→TRY = TRY per EUR ÷ BRL per EUR, DL-002) are calculated in the DWH in S04. Note for S04: round only the final amount to 2 decimals, never the intermediate rate, and test the `DECIMAL` division precision.
- **E20:** Cron jobs run inside WSL (Ubuntu) and reach SQL Server on Windows through WSL mirrored networking (`networkingMode=mirrored` in `.wslconfig`), so the connection uses `localhost` and does not depend on any IP address (in NAT mode the WSL address can change on every restart). Also needed: TCP/IP enabled in SQL Server (port 1433, to be checked on Friday), Microsoft ODBC Driver 18 and `unixODBC` in Ubuntu, a separate Linux virtual environment (the Windows `.venv` does not work in Linux), `TrustServerCertificate=yes` as on Windows. Port 1433 is not opened to the internet. Task Scheduler is not used, because the plan keeps WSL + cron (A2).
- **E21:** Python keeps logging to stderr (`logging`, as in `load_oltp`); cron redirects the output to `logs/<job>.log` (`>> logs/simulator.log 2>&1`). Linux `logrotate` rotates the files (e.g. daily, keep 14, compress). `logs/` is added to `.gitignore`. No log-file code in Python, so nothing changes when the jobs move to Docker (S06) and Airflow (S08), which read stdout/stderr.

## 6. Risks and open questions
**Risks**
- Python pace: project tasks take longer than estimated; the plan may not fit. Discussed when it happens (A2).
- Three new tools in one sprint (A3, B8.1).
- Monday carries three S01 tasks on top of its own plan.

**Open questions**
- [ ] fast_executemany comparison: measure 100k rows instead of 1M?
- [ ] fast_executemany comparison: benchmark into a temp table `#geo_bench` instead of `dbo.geolocation`?
- [ ] fast_executemany comparison: write the report as PERF-001 (the S05 report becomes PERF-002)?
- [x] Simulator IDs: `uuid4().hex` (no real collision, so the Saturday Type B cannot happen) or sequential IDs; or change the Type B scenario? → `uuid4().hex`; Type B becomes a lost status update (B7, 2026-12-13)
- [x] New vs returning customers: ratio; new `customer_id` with existing `customer_unique_id` for returning ones; Faker cities/zips taken from existing geolocation values? → 30 % returning (business choice); addresses from existing `geolocation` values (B8, 2026-12-13)
- [x] Faker's role after B8: `customer_unique_id` can come from `uuid4().hex`, so is Faker still needed in S02, and does the Tuesday task "Generate new customers with Faker" keep its title? → No Faker in S02; task renamed (B8.1, 2026-12-13)
- [x] Products, sellers and prices: pick existing products/sellers; sample price and freight from `order_items`? → existing (product, seller) pairs; past price ± small change (B9, 2026-12-13)
- [x] Items per order: follow the Olist distribution (one row per unit, `order_item_id` 1, 2, 3 …)? → yes (B9.1, 2026-12-13)
- [x] Payments: must the payment total equal items + freight? → equal, plus interest on long installments (B10, 2026-12-13)
- [x] Payments: payment type and installment counts sampled from the Olist distribution? → yes (B10.2, 2026-12-13)
- [x] Payments: split some orders into several payments (e.g. voucher + card) at the Olist rate? → yes (B10.3, 2026-12-13)
- [x] Add the payment vs items + freight difference to DD as a new data issue (DD-I10)? → yes, as a separate small docs change (B10.4, 2026-12-13)
- [x] Date gap: simulator writes 2026 timestamps after Olist ends in 2018; accept the gap or use simulated time? → real time, gap accepted (B11, 2026-12-13)
- [x] Reviews for delivered orders: in scope or not? → not in S02 (B12, 2026-12-13)
- [ ] For AN-S03: add reviews for delivered orders to the simulator (score sampled from Olist, lower for late deliveries; CDC on `dbo.order_reviews`)?
- [x] Status flow: which of the 8 Olist statuses are used, and which transitions are invalid? → full Olist flow; no cancel after `shipped` (C13, 2026-12-13)
- [x] Status timing: time from approved to delivered, cancel rate, late deliveries? → sampled from Olist; speed factor `SHOPTR_SIM_SPEED` (C14, 2026-12-13)
- [x] Add the orders with steps out of order (e.g. carrier date before approval) to DD as DD-I12, in the same docs task as DD-I10/DD-I11? → yes; 1,373 delivered orders: 1,350 carrier before approval, 23 customer delivery before carrier (C14.1, 2026-12-13)
- [x] `orders` has no last-modified column: add one (`updated_at` / `rowversion`, needs a DL entry because DL-003 keeps the source as-is), a change table, or CDC? → CDC; tables unchanged; DL-004 (C15, 2026-12-13)
- [x] DL-004: who writes it (me, or a Claude draft reviewed by me)? → Claude draft, reviewed by me (2026-12-13)
- [x] CDC scope: only `dbo.orders`, or every table the simulator writes (`orders`, `order_items`, `order_payments`, `customers`) so S03 does not miss inserts made before CDC is enabled? → the four tables the simulator writes (C15.1, 2026-12-13)
- [x] `fx_rates`: database and schema? → `ShopTR_DWH.stg.fx_rates` (D16, 2026-12-13)
- [x] `stg.fx_rates` columns and key (date, currency, rate, source, published date, `is_filled`)? → long format, `published_date` instead of `is_filled` (D16.1, 2026-12-13)
- [x] FX history: full ECB history from 2016 or daily only? → history once from 2016-01-01, then daily (D17, 2026-12-13)
- [x] FX at 07:00 before ECB publishes: use the last valid rate for today; update it when the real rate arrives? → no row for today; fill up to yesterday; rows never change (D18, 2026-12-13)
- [x] FX cross rates (BRL→TRY): stored or calculated at query time; decimal places? → calculated in the DWH in S04; round only the final amount (D19, 2026-12-13)
- [x] WSL to SQL Server on Windows: Linux ODBC driver, host IP, firewall; or Windows Task Scheduler? → WSL mirrored networking, `localhost` (E20, 2026-12-13)
- [x] Log files: location (`logs/`, git-ignored) and rotation? → stderr + cron redirect to `logs/`; `logrotate` (E21, 2026-12-13)

## 7. Resulting tasks
Full WA-01 texts (steps, acceptance) are written on the day each task starts, together in the pair session; the Tuesday CDC task text is already drafted in the session. Changes to the board:
- Thursday "Fetch USD/EUR rates from the TCMB EVDS API" → "Fetch daily ECB euro reference rates (TRY, USD, BRL)" (A1).
- S01 carry-over moved to Monday: fast_executemany comparison, error handling and row-count validation, order_reviews primary key (Type A).
- Wednesday CI task: acceptance includes `pytest -m "not db"` (A5).
- S02 definition of done: remove "Query Store analysis written" (A4).
- New Tuesday task: "Enable CDC on the OLTP (DL-004)" (C15).
- New small docs task: add DD-I10 (payment total vs items + freight) to the data dictionary (B10.4).
- Same docs task also adds DD-I11 (canceled orders with carrier or delivery dates) (C13) and DD-I12 (delivered orders with steps out of order) (C14.1).
- Tuesday "Generate new customers with Faker" → "Generate new and returning customers" (B8, B8.1).
- Tuesday "Simulator v1": description adds "IDs are generated with `uuid4().hex`" (B7).
- Wednesday "Order status updates": description adds "No concurrency protection in this task; tested and fixed in the Saturday Type B ticket" (B7).
- Saturday Type B → "🐞 [B] Two simulator runs update the same order at once → lost status update; fix it", with How to trigger and Expected vs actual (B7).
