-- v_campaign_summary.sql
USE adpulse;

CREATE OR REPLACE VIEW v_campaign_summary AS
SELECT
    c.campaign_id,
    c.campaign_name,
    c.company,
    c.campaign_type,
    c.target_audience,
    c.customer_segment,
    c.location,
    ch.channel_name,
    ch.channel_type,
    SUM(f.impressions)                            AS impressions,
    SUM(f.clicks)                                 AS clicks,
    SUM(f.conversions)                            AS conversions,
    SUM(f.spend)                                  AS spend,
    SUM(f.revenue)                                AS revenue,
    CASE WHEN SUM(f.impressions) > 0
         THEN SUM(f.clicks) / SUM(f.impressions) END AS ctr,
    CASE WHEN SUM(f.spend) > 0
         THEN SUM(f.revenue) / SUM(f.spend) END     AS roas,
    CASE WHEN SUM(f.conversions) > 0
         THEN SUM(f.spend) / SUM(f.conversions) END AS cpa,
    AVG(f.engagement_score)                       AS avg_engagement,
    MIN(f.perf_date)                              AS first_perf_date,
    MAX(f.perf_date)                              AS last_perf_date
FROM fact_campaign_performance f
JOIN dim_campaign c ON c.campaign_id = f.campaign_id
LEFT JOIN dim_channel ch ON ch.channel_id = f.channel_id
GROUP BY c.campaign_id, c.campaign_name, c.company, c.campaign_type,
         c.target_audience, c.customer_segment, c.location,
         ch.channel_name, ch.channel_type;
