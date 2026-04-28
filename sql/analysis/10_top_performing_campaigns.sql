-- 10_top_performing_campaigns.sql
-- Top campaigns by a blended score = z(roas) * 0.6 + z(log spend) * 0.4.
USE adpulse;

WITH base AS (
    SELECT
        campaign_id,
        campaign_name,
        channel_name,
        spend,
        revenue,
        roas
    FROM v_campaign_summary
    WHERE spend > 0 AND roas IS NOT NULL
),
stats AS (
    SELECT
        AVG(roas)            AS mu_roas,
        STDDEV_POP(roas)     AS sd_roas,
        AVG(LOG(spend + 1))            AS mu_logspend,
        STDDEV_POP(LOG(spend + 1))     AS sd_logspend
    FROM base
)
SELECT
    b.campaign_id,
    b.campaign_name,
    b.channel_name,
    ROUND(b.spend, 2)   AS spend,
    ROUND(b.revenue, 2) AS revenue,
    ROUND(b.roas, 3)    AS roas,
    ROUND(
        0.6 * (b.roas - s.mu_roas) / NULLIF(s.sd_roas, 0)
        + 0.4 * (LOG(b.spend + 1) - s.mu_logspend) / NULLIF(s.sd_logspend, 0),
        3
    ) AS efficiency_score
FROM base b
CROSS JOIN stats s
ORDER BY efficiency_score DESC
LIMIT 25;
