-- 07_ltv_by_segment.sql
-- Avg LTV (proxy: total_spend) by RFM segment + customer count.
USE adpulse;

WITH segmented AS (
    SELECT
        customer_id,
        monetary,
        frequency,
        recency_days,
        CASE
            WHEN r_score = 1 AND f_score <= 2 AND m_score <= 2 THEN 'Champion'
            WHEN r_score <= 2 AND f_score <= 2                   THEN 'Loyal'
            WHEN r_score <= 2 AND f_score >= 3                   THEN 'Recent'
            WHEN r_score >= 4 AND f_score <= 2                   THEN 'At Risk'
            WHEN r_score = 5 AND f_score >= 4                    THEN 'Lost'
            ELSE 'Potential'
        END AS segment
    FROM v_customer_rfm
)
SELECT
    segment,
    COUNT(*)                                AS customers,
    ROUND(AVG(monetary), 2)                 AS avg_ltv,
    ROUND(SUM(monetary), 2)                 AS total_revenue,
    ROUND(AVG(frequency), 2)                AS avg_frequency,
    ROUND(AVG(recency_days), 1)             AS avg_recency_days
FROM segmented
GROUP BY segment
ORDER BY total_revenue DESC;
