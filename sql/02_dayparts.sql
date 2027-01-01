-- Question B1: Delivered orders, late orders (>10 min), and SLA compliance by 5 day-parts
WITH base AS (
    SELECT
        CAST(STRFTIME('%H', order_ts) AS INTEGER) AS hr,
        CAST(delivery_minutes AS REAL) AS mins
    FROM orders_clean
    WHERE status = 'delivered'
),
bucketed AS (
    SELECT
        CASE
            WHEN hr BETWEEN 7 AND 10 THEN 'Morning (07-10)'
            WHEN hr BETWEEN 11 AND 14 THEN 'Midday (11-14)'
            WHEN hr BETWEEN 15 AND 18 THEN 'Afternoon (15-18)'
            WHEN hr BETWEEN 19 AND 21 THEN 'Evening (19-21)'
            WHEN hr BETWEEN 22 AND 23 THEN 'Night (22-23)'
            ELSE 'Other'
        END AS day_part,
        mins
    FROM base
)
SELECT
    day_part,
    COUNT(*) AS orders,
    SUM(CASE WHEN mins > 10 THEN 1 ELSE 0 END) AS late_orders,
    ROUND(100.0 * AVG(CASE WHEN mins <= 10 THEN 1.0 ELSE 0.0 END), 2) AS compliance_pct
FROM bucketed
GROUP BY day_part
ORDER BY late_orders DESC;
