-- 03_rfm_segmentation.sql
-- Builds NTILE-based RFM scores and applies a 6-segment classification.
USE adpulse;

SELECT
    customer_id,
    recency_days,
    frequency,
    monetary,
    r_score, f_score, m_score,
    CONCAT(r_score, f_score, m_score) AS rfm_code,
    CASE
        WHEN r_score = 1 AND f_score <= 2 AND m_score <= 2 THEN 'Champion'
        WHEN r_score <= 2 AND f_score <= 2                   THEN 'Loyal'
        WHEN r_score <= 2 AND f_score >= 3                   THEN 'Recent'
        WHEN r_score >= 4 AND f_score <= 2                   THEN 'At Risk'
        WHEN r_score = 5 AND f_score >= 4                    THEN 'Lost'
        ELSE 'Potential'
    END AS segment
FROM v_customer_rfm
ORDER BY monetary DESC;
