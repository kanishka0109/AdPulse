-- 06_channel_attribution.sql
-- Channel-level spend, revenue, ROAS, CPA, CTR; feeds CMO overview.
USE adpulse;

SELECT
    ch.channel_type,
    ch.channel_name,
    COUNT(DISTINCT f.campaign_id)                     AS campaigns,
    SUM(f.impressions)                                AS impressions,
    SUM(f.clicks)                                     AS clicks,
    SUM(f.conversions)                                AS conversions,
    ROUND(SUM(f.spend), 2)                            AS spend,
    ROUND(SUM(f.revenue), 2)                          AS revenue,
    ROUND(SUM(f.revenue) - SUM(f.spend), 2)           AS net_profit,
    ROUND(SUM(f.clicks) / NULLIF(SUM(f.impressions), 0), 4) AS ctr,
    ROUND(SUM(f.revenue) / NULLIF(SUM(f.spend), 0), 3)      AS roas,
    ROUND(SUM(f.spend)   / NULLIF(SUM(f.conversions), 0), 2) AS cpa
FROM fact_campaign_performance f
LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
GROUP BY ch.channel_type, ch.channel_name
ORDER BY revenue DESC;
