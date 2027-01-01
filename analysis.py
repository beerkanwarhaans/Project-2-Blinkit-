import pandas as pd

df = pd.read_csv("orders_clean.csv")
delivered = df[df["status"] == "delivered"].copy()
delivered["on_time"] = (delivered["delivery_minutes"] <= 10).astype(int)
delivered["late"] = (delivered["delivery_minutes"] > 10).astype(int)
delivered["order_dt"] = pd.to_datetime(delivered["order_ts"])
delivered["hour"] = delivered["order_dt"].dt.hour

def day_part(h):
    if 7 <= h <= 10:
        return "Morning (07-10)"
    if 11 <= h <= 14:
        return "Midday (11-14)"
    if 15 <= h <= 18:
        return "Afternoon (15-18)"
    if 19 <= h <= 21:
        return "Evening (19-21)"
    if 22 <= h <= 23:
        return "Night (22-23)"
    return "Other"

delivered["day_part"] = delivered["hour"].apply(day_part)

overall_sla = delivered["on_time"].mean() * 100
print(f"Overall SLA Compliance: {overall_sla:.2f}% (target 90.00%, gap {overall_sla - 90:.2f} pp)")

print("\n--- SLA by City ---")
by_city = delivered.groupby("city").agg(
    orders=("order_id", "count"),
    compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
    avg_mins=("delivery_minutes", "mean"),
    p95_mins=("delivery_minutes", lambda s: s.quantile(0.95)),
)
print(by_city.to_string())

print("\n--- Top 5 Categories by Late Volume ---")
by_cat = delivered.groupby("category").agg(
    orders=("order_id", "count"),
    late_orders=("late", "sum"),
    compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
).sort_values("late_orders", ascending=False)
print(by_cat.head(5).to_string())

print("\n--- SLA by Day-Part ---")
by_dp = delivered.groupby("day_part").agg(
    orders=("order_id", "count"),
    late_orders=("late", "sum"),
    compliance_pct=("on_time", lambda s: round(s.mean() * 100, 2)),
).sort_values("late_orders", ascending=False)
print(by_dp.to_string())