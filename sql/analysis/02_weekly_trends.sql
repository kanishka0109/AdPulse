-- 02_weekly_trends.sql
-- Weekly spend, revenue, ROAS per channel with WoW delta.
USE adpulse;

WITH weekly AS (
    SELECT
        ch.channel_name,
        DATE(DATE_SUB(f.perf_date, INTERVAL WEEKDAY(f.perf_date) DAY)) AS week_start,
        SUM(f.spend)   AS spend,
        SUM(f.revenue) AS revenue,
        SUM(f.clicks)  AS clicks
    FROM fact_campaign_performance f
    LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
    GROUP BY ch.channel_name, week_start
)
SELECT
    channel_name,
    week_start,
    spend,
    revenue,
    CASE WHEN spend > 0 THEN revenue / spend END AS roas,
    revenue - LAG(revenue) OVER (PARTITION BY channel_name ORDER BY week_start) AS revenue_wow,
    spend   - LAG(spend)   OVER (PARTITION BY channel_name ORDER BY week_start) AS spend_wow
FROM weekly
ORDER BY channel_name, week_start;
