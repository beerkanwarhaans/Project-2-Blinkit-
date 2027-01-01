-- Question A3: Overall SLA compliance, compliance by city, and compliance by week (weeks 1 to 4)
WITH delivered AS (
    SELECT
        city,
        CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week_num,
        CAST(delivery_minutes AS REAL) AS mins
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT
    'OVERALL' AS city,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN mins <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * AVG(CASE WHEN mins <= 10 THEN 1.0 ELSE 0.0 END), 2) AS compliance_pct
FROM delivered
UNION ALL
SELECT
    city,
    COUNT(*),
    SUM(CASE WHEN mins <= 10 THEN 1 ELSE 0 END),
    ROUND(100.0 * AVG(CASE WHEN mins <= 10 THEN 1.0 ELSE 0.0 END), 2)
FROM delivered
GROUP BY city;

WITH delivered AS (
    SELECT
        CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week_num,
        CAST(delivery_minutes AS REAL) AS mins
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT
    week_num AS week_1_to_4,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN mins <= 10 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * AVG(CASE WHEN mins <= 10 THEN 1.0 ELSE 0.0 END), 2) AS compliance_pct
FROM delivered
GROUP BY week_num
ORDER BY week_num;
