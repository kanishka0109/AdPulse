-- 01_campaign_performance.sql
-- Ranks all campaigns by ROAS, with CTR, CPA, spend, revenue, clicks, conversions.
USE adpulse;

SELECT
    campaign_id,
    campaign_name,
    channel_name,
    company,
    spend,
    revenue,
    clicks,
    impressions,
    conversions,
    ROUND(ctr, 4)              AS ctr,
    ROUND(roas, 3)             AS roas,
    ROUND(cpa, 2)              AS cpa,
    ROUND(avg_engagement, 2)   AS avg_engagement
FROM v_campaign_summary
WHERE spend > 0
ORDER BY roas DESC
LIMIT 100;
