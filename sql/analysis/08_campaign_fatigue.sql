-- 08_campaign_fatigue.sql
-- Flags campaigns whose CTR has declined materially in their second half vs first half.
USE adpulse;

WITH per_campaign AS (
    SELECT
        f.campaign_id,
        c.campaign_name,
        ch.channel_name,
        MIN(f.perf_date) AS first_date,
        MAX(f.perf_date) AS last_date,
        DATEDIFF(MAX(f.perf_date), MIN(f.perf_date)) AS run_days
    FROM fact_campaign_performance f
    JOIN dim_campaign c ON c.campaign_id = f.campaign_id
    LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
    GROUP BY f.campaign_id, c.campaign_name, ch.channel_name
    HAVING run_days >= 7
),
halves AS (
    SELECT
        f.campaign_id,
        CASE
            WHEN f.perf_date <= DATE_ADD(p.first_date, INTERVAL FLOOR(p.run_days / 2) DAY)
                THEN 'first_half'
            ELSE 'second_half'
        END AS phase,
        SUM(f.clicks)      AS clicks,
        SUM(f.impressions) AS impressions
    FROM fact_campaign_performance f
    JOIN per_campaign p USING (campaign_id)
    GROUP BY f.campaign_id, phase
),
pivoted AS (
    SELECT
        campaign_id,
        SUM(CASE WHEN phase = 'first_half'  THEN clicks      END) AS clicks_first,
        SUM(CASE WHEN phase = 'first_half'  THEN impressions END) AS impr_first,
        SUM(CASE WHEN phase = 'second_half' THEN clicks      END) AS clicks_second,
        SUM(CASE WHEN phase = 'second_half' THEN impressions END) AS impr_second
    FROM halves
    GROUP BY campaign_id
)
SELECT
    p.campaign_id,
    pc.campaign_name,
    pc.channel_name,
    ROUND(p.clicks_first  / NULLIF(p.impr_first, 0),  5) AS ctr_first_half,
    ROUND(p.clicks_second / NULLIF(p.impr_second, 0), 5) AS ctr_second_half,
    ROUND(
        (p.clicks_second / NULLIF(p.impr_second, 0))
        - (p.clicks_first / NULLIF(p.impr_first, 0)),
        5
    ) AS ctr_delta
FROM pivoted p
JOIN per_campaign pc USING (campaign_id)
WHERE p.impr_first > 0 AND p.impr_second > 0
ORDER BY ctr_delta ASC
LIMIT 50;
