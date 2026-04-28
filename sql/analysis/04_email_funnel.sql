-- 04_email_funnel.sql
-- Per-campaign email funnel.
USE adpulse;

SELECT
    last_campaign_name,
    recipients,
    emails_sent,
    emails_delivered,
    emails_opened,
    emails_clicked,
    ROUND(delivery_rate, 4)        AS delivery_rate,
    ROUND(open_rate, 4)            AS open_rate,
    ROUND(click_through_rate, 4)   AS click_to_open_rate,
    ROUND(overall_click_rate, 4)   AS click_rate
FROM v_email_funnel
ORDER BY emails_sent DESC
LIMIT 50;
