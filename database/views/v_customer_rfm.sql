-- v_customer_rfm.sql
USE adpulse;

CREATE OR REPLACE VIEW v_customer_rfm AS
SELECT
    cb.customer_id,
    cb.recency_days,
    cb.num_purchases   AS frequency,
    cb.total_spend     AS monetary,
    NTILE(5) OVER (ORDER BY cb.recency_days ASC)   AS r_score,  -- low recency = 1 (best)
    NTILE(5) OVER (ORDER BY cb.num_purchases DESC) AS f_score,
    NTILE(5) OVER (ORDER BY cb.total_spend DESC)   AS m_score,
    c.country,
    c.age,
    c.income
FROM fact_customer_behavior cb
JOIN dim_customer c ON c.customer_id = cb.customer_id;
