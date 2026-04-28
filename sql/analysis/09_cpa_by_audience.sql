-- 09_cpa_by_audience.sql
-- CPA + ROAS by target audience and channel.
USE adpulse;

SELECT
    c.target_audience,
    ch.channel_name,
    COUNT(DISTINCT c.campaign_id)                          AS campaigns,
    ROUND(SUM(f.spend), 2)                                  AS spend,
    SUM(f.conversions)                                      AS conversions,
    ROUND(SUM(f.spend) / NULLIF(SUM(f.conversions), 0), 2)  AS cpa,
    ROUND(SUM(f.revenue) / NULLIF(SUM(f.spend), 0), 3)      AS roas
FROM fact_campaign_performance f
JOIN dim_campaign c   ON c.campaign_id = f.campaign_id
LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
WHERE c.target_audience IS NOT NULL
GROUP BY c.target_audience, ch.channel_name
HAVING conversions > 0
ORDER BY cpa ASC;
