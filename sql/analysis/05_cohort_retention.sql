-- 05_cohort_retention.sql
-- Acquisition-month cohort retention based on enrollment + last_purchase_date.
-- For each enrollment cohort, % of customers active (made a purchase) in each month
-- since acquisition.
USE adpulse;

WITH base AS (
    SELECT
        c.customer_id,
        DATE_FORMAT(c.enrollment_date, '%Y-%m-01')      AS cohort_month,
        DATE_FORMAT(cb.last_purchase_date, '%Y-%m-01')  AS active_month
    FROM dim_customer c
    JOIN fact_customer_behavior cb USING (customer_id)
    WHERE c.enrollment_date IS NOT NULL
      AND cb.last_purchase_date IS NOT NULL
),
cohorts AS (
    SELECT
        cohort_month,
        TIMESTAMPDIFF(MONTH, cohort_month, active_month) AS months_since_signup,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM base
    WHERE TIMESTAMPDIFF(MONTH, cohort_month, active_month) BETWEEN 0 AND 24
    GROUP BY cohort_month, months_since_signup
),
sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_id) AS cohort_size
    FROM base
    GROUP BY cohort_month
)
SELECT
    s.cohort_month,
    s.cohort_size,
    c.months_since_signup,
    c.active_customers,
    ROUND(c.active_customers / s.cohort_size, 4) AS retention_pct
FROM cohorts c
JOIN sizes  s USING (cohort_month)
ORDER BY s.cohort_month, c.months_since_signup;
