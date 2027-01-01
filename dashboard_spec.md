# Quick-Commerce Delivery SLA Dashboard Specification

## 1. Canvas & Layout (1200 × 768)
Fixed desktop canvas sized at **1200 × 768 px**, arranged top-to-bottom for a 10-second executive scan:

1. **Header & Controls Bar (y: 0–72 px):** Dashboard title, global **City** filter dropdown, and **Top-N** parameter slider.
2. **Row 1 — KPI Banner (y: 72–192 px):** Sheet 1 (Overall SLA Compliance vs. 90% Target).
3. **Row 2 — Trend & Peak Analysis (y: 192–468 px):**
   - Left (600 px): Sheet 2 (Weekly SLA Compliance Trend, Weeks 1–4).
   - Right (600 px): Sheet 3 (SLA Compliance & Late Orders by Day-Part).
4. **Row 3 — Diagnostic Breakdown (y: 468–768 px):**
   - Left (650 px): Sheet 4 (Dark-Store Cluster Compliance vs. 90% Target).
   - Right (550 px): Sheet 5 (Top-N Categories by Late Order Volume).

---

## 2. Worksheets (5)

| # | Worksheet Name | Chart Type | Metrics / Fields | Purpose |
|---|----------------|------------|------------------|---------|
| 1 | `01_KPI_SLA_vs_Target` | KPI Card + Reference Line | SLA Compliance %, Total Delivered Orders, Variance vs. `90.0%` target | Shows current performance at a glance with red/green status vs. target. |
| 2 | `02_Weekly_Trend` | Line Chart | `week_1_to_4` (X-axis), SLA Compliance % (Y-axis), `90.0%` constant reference line | Tracks whether SLA performance is improving, flat, or deteriorating across Weeks 1–4. |
| 3 | `03_Daypart_Breakdown` | Combo / Bar Chart | 5 Day-Parts (`Morning`, `Midday`, `Afternoon`, `Evening`, `Night`), Late Orders count, SLA Compliance % | Pinpoints peak congestion windows driving late deliveries (>10 min). |
| 4 | `04_Cluster_Performance` | Horizontal Bar Chart | `cluster`, SLA Compliance %, Late Orders; color-encoded **Green** (`>= 90%`) / **Red** (`< 90%`) | Isolates underperforming dark-store clusters inside each city. |
| 5 | `05_Category_Late_Volume` | Sorted Horizontal Bar Chart | `category` (filtered by `Top-N` parameter), Late Orders count, SLA Compliance % | Surfaces the highest-volume late categories to prioritize picking/packing fixes. |

---

## 3. Global Filters & Parameters

- **Global `City` Filter:** Single-select / multi-select dropdown (includes `All`) applied across **all 5 worksheets** so leaders can switch between overall and city-level diagnostics without losing context.
- **`Top-N` Parameter (Sheet 5):** Integer range **`3` to `8`**, step `1`, **default `5`**, dynamically controlling how many categories appear in `05_Category_Late_Volume`.

---

## 4. Annotations (3 Required Types)

1. **Mark Annotation (Sheet 4 — Cluster Performance):** Attached directly to the worst-performing cluster bar, displaying its exact cluster ID, compliance %, and late order count (e.g., *"Lowest SLA cluster — Hypothesis: rider shortage or high peak load"*).
2. **Point Annotation (Sheet 2 — Weekly Trend):** Placed on the lowest weekly data point coordinate to highlight the sharpest dip below the 90% SLA target line.
3. **Area Annotation (Sheet 3 — Day-Part Breakdown):** Shaded background region covering the **Evening (19–21)** and **Night (22–23)** peak windows, labeled *"Peak Demand Window — Hypothesis: dispatch/traffic bottleneck"*.

---

## 5. Refresh Cadence & Cost Note

- **Refresh Cadence:** **Daily incremental extract at 06:00 IST** (covers previous day's completed orders) with a **full weekly rebuild every Monday at 04:00 IST** to reconcile late-arriving status updates and cancellations.
- **Cost Note:** Using a daily scheduled extract rather than a live query connection avoids repeatedly scanning all `20,432`+ clean order rows on every filter click, minimizing warehouse compute credits and keeping dashboard load times under 2 seconds.