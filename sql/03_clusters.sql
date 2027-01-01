-- Question B2: Rank all 8 dark-store clusters inside each city from worst to best late rate
WITH stats AS (
    SELECT
        city,
        cluster,
        COUNT(*) AS orders,
        SUM(CASE WHEN CAST(delivery_minutes AS REAL) > 10 THEN 1 ELSE 0 END) AS late_orders,
        1.0 * SUM(CASE WHEN CAST(delivery_minutes AS REAL) > 10 THEN 1 ELSE 0 END) / COUNT(*) AS late_rate,
        ROUND(100.0 * AVG(CASE WHEN CAST(delivery_minutes AS REAL) <= 10 THEN 1.0 ELSE 0.0 END), 2) AS compliance_pct
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT
    city,
    cluster,
    orders,
    late_orders,
    compliance_pct,
    ROUND(late_rate * 100, 2) AS late_rate_pct,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS worst_to_best_rank
FROM stats
ORDER BY city, worst_to_best_rank, cluster;
