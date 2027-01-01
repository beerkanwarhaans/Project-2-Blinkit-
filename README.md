# Project 2: Quick-Commerce Delivery SLA Diagnostic

## How to Run (Reproducibility)
Run the scripts in this exact order from the repository root (`make_data.py` is kept **untouched** as provided):

```bash
python make_data.py
python clean.py
python pipeline.py
python analysis.py
```

### Repository Structure
- `make_data.py` — Data generator (untouched)
- `clean.py` — Deduplication, test-record removal, city normalization, reconciliation table
- `pipeline.py` — Runs all SQL queries against `orders_clean.csv` using in-memory SQLite
- `analysis.py` — Python SLA diagnostic summary (overall, city, category, day-part)
- `sql/01_baseline.sql` — Baseline SLA compliance queries (A3)
- `sql/02_dayparts.sql` — Day-part late order analysis (B1)
- `sql/03_clusters.sql` — Dark-store cluster ranking per city (B2)
- `dashboard_spec.md` — BI dashboard layout, filters, annotations, refresh & cost specification
- `README.md` — Full diagnostic write-up (`A1`–`E5`)

---

## Section A: Data Integrity & Baseline

### A1. Problem Statement & SLA Definition
Diagnose why quick-commerce delivery SLA compliance (orders delivered within **10 minutes** or less, `delivery_minutes <= 10`) is below the **90.00%** target across cities, weeks, day-parts, dark-store clusters, and product categories.

### A2. Data Cleaning & Reconciliation (`clean.py`)
Cleaning steps applied in `clean.py`:
1. Removed exact duplicate rows.
2. Removed test account records (`customer_id == 'test_01'`).
3. Joined `dark_stores.csv` on `store_id` to standardize city name variants and attach `cluster`.

| metric | count |
|---|---:|
| `raw_rows` | 20702 |
| `duplicates_removed` | 240 |
| `test_records_removed` | 30 |
| `clean_rows` | 20432 |
| `cancelled` | 660 |
| `delivered` | 19772 |

*(Note: All SLA calculations use the `19,772` delivered orders.)*

### A3. Baseline SLA Compliance (`sql/01_baseline.sql`)
```text
RUNNING: sql/01_baseline.sql
        city  delivered_orders  on_time_orders  compliance_pct
     OVERALL             19772           16659           84.26
   Bengaluru              9825            8343           84.92
      Mumbai              9947            8316           83.60

 week_1_to_4  delivered_orders  on_time_orders  compliance_pct
           1              4936            4270           86.51
           2              4960            4242           85.52
           3              4935            4132           83.73
           4              4941            4015           81.26
           
```
  ## Section B: Peak Window & Cluster Diagnostics

### B1. Day-Part Analysis (`sql/02_dayparts.sql`)
```text
RUNNING: sql/02_dayparts.sql
         day_part  orders  late_orders  compliance_pct
  Evening (19-21)    7387         2197           70.26
  Morning (07-10)    3509          274           92.19
Afternoon (15-18)    3739          268           92.83
   Midday (11-14)    3253          240           92.62
    Night (22-23)    1884          134           92.89
```

### B2. Dark-Store Cluster Ranking (sql/03_clusters.sql)
RUNNING: sql/03_clusters.sql
     city      cluster  orders  late_orders  compliance_pct  late_rate_pct  worst_to_best_rank
Bengaluru   Whitefield    2478          633           74.46          25.54                   1
Bengaluru  Koramangala    2473          289           88.31          11.69                   2
Bengaluru  Indiranagar    2399          276           88.50          11.50                   3
Bengaluru   HSR Layout    2475          284           88.53          11.47                   4
   Mumbai  Lower Parel    2534          420           83.43          16.57                   1
   Mumbai Andheri West    2466          404           83.62          16.38                   2
   Mumbai        Powai    2460          402           83.66          16.34                   3
   Mumbai       Bandra    2487          405           83.72          16.28                   4


### B3. Python Summary Output (analysis.py)
Overall SLA Compliance: 84.26% (target 90.00%, gap -5.74 pp)

--- SLA by City ---
           orders  compliance_pct  avg_mins  p95_mins
city                                                 
Bengaluru    9825           84.92  7.665924      12.4
Mumbai       9947           83.60  7.693556      12.7

--- Top 5 Categories by Late Volume ---
                     orders  late_orders  compliance_pct
category                                                
Grocery & Staples      5429          784           85.56
Fruits & Vegetables    3874          772           80.07
Snacks & Beverages     3293          459           86.06
Dairy & Bakery         2912          409           85.95
Ice Cream & Frozen     2387          404           83.07

--- SLA by Day-Part ---
                   orders  late_orders  compliance_pct
day_part                                              
Evening (19-21)      7387         2197           70.26
Morning (07-10)      3509          274           92.19
Afternoon (15-18)    3739          268           92.83
Midday (11-14)       3253          240           92.62
Night (22-23)        1884          134           92.89
'''

---

## Section C: Root-Cause Hypotheses

Every causal claim below is explicitly labeled as a **Hypothesis** and requires operational validation before committing capital:

- **Hypothesis (Peak Day-Part Congestion):** Evening (`19–21`) and Night (`22–23`) windows likely experience higher late rates due to order surges outpacing active rider supply and increased road traffic.
- **Hypothesis (Weekly Deterioration):** The downward SLA compliance trend across Weeks 1–4 is a **Hypothesis** for compounding order demand, rider shift friction, or dark-store stockout/prep drift rather than proven causation.
- **Hypothesis (Underperforming Clusters):** The lowest-ranked dark-store clusters per city likely suffer from localized rider shortages, sub-optimal store-to-zone radius, or picker bottlenecks during peak hours.
- **Hypothesis (Category Bottlenecks):** High-volume late categories likely take longer to pick/pack (e.g., fragile, chilled, or multi-item baskets) or sit farther from the dispatch counter inside dark stores.


---

## Section D: Dashboard Specification

Full layout and BI requirements are documented in `dashboard_spec.md`:

- **Canvas:** Fixed `1200 × 768` desktop layout arranged top-to-bottom for a 10-second executive scan.
- **Worksheets (5):**
  1. Overall SLA Compliance vs. `90.0%` target (KPI card + variance)
  2. Weekly SLA Compliance Trend (Weeks 1–4 line chart + `90.0%` reference line)
  3. Day-Part Breakdown (late orders & compliance across Morning, Midday, Afternoon, Evening, Night)
  4. Dark-Store Cluster Performance (green `>= 90%` / red `< 90%` bars)
  5. Top-N Categories by Late Order Volume
- **Global Filter & Parameter:** Global `City` filter across all 5 sheets; `Top-N` parameter (`3–8`, default `5`) on Sheet 5.
- **Annotations (3):** Mark annotation (worst cluster), point annotation (lowest weekly dip), and area annotation (Evening/Night peak window).
- **Refresh Cadence & Cost Note:** Daily incremental extract at `06:00 IST` with a weekly full rebuild every Monday at `04:00 IST` to avoid repeated full scans of `20,432` clean rows and keep query compute costs low.


---

## Section E: Recommendations & Next Steps

### E1. Operational Actions (Immediate)
- **Peak Staffing:** Reallocate rider shifts toward the worst-performing day-parts identified in `B1` (**Hypothesis:** reduces dispatch queue wait time).
- **Cluster Triage:** Audit the bottom-ranked clusters from `B2` for picker staffing, stockout substitutions, and average delivery radius (**Hypothesis:** addresses localized delays rather than over-hiring citywide).

### E2. Category & Packing Improvements
- Pre-stage or reposition the top 5 late-volume categories from `analysis.py` closer to the packing station during peak hours (**Hypothesis:** trims pick-and-pack seconds per order).

### E3. Data & Measurement Improvements
- Add timestamps for each stage (`order_placed` -> `picked` -> `packed` -> `rider_assigned` -> `delivered`) so future diagnostics separate store-prep delay from road-travel delay.
- Track active rider count and weather/traffic indicators alongside order volume.

### E4. Monitoring Plan
- Review the dashboard daily at city/cluster level against the `90.0%` SLA target, focusing first on clusters flagged red in Sheet 4.

### E5. Limitations & Assumptions
- Synthetic dataset generated via `make_data.py` with no rider-level, traffic, weather, or stage-level timestamps; therefore, causal claims remain **Hypotheses**.
- Cancelled orders (`660`) are excluded from SLA delivery-time calculations and should be monitored separately for fulfillment reliability.
