-- v_email_funnel.sql
USE adpulse;

CREATE OR REPLACE VIEW v_email_funnel AS
SELECT
    last_campaign_name,
    COUNT(*)                              AS recipients,
    SUM(emails_sent)                      AS emails_sent,
    SUM(emails_delivered)                 AS emails_delivered,
    SUM(emails_opened)                    AS emails_opened,
    SUM(emails_clicked)                   AS emails_clicked,
    CASE WHEN SUM(emails_sent) > 0
         THEN SUM(emails_delivered) / SUM(emails_sent) END AS delivery_rate,
    CASE WHEN SUM(emails_delivered) > 0
         THEN SUM(emails_opened) / SUM(emails_delivered) END AS open_rate,
    CASE WHEN SUM(emails_opened) > 0
         THEN SUM(emails_clicked) / SUM(emails_opened) END AS click_through_rate,
    CASE WHEN SUM(emails_sent) > 0
         THEN SUM(emails_clicked) / SUM(emails_sent) END AS overall_click_rate
FROM fact_email_performance
WHERE last_campaign_name IS NOT NULL
GROUP BY last_campaign_name;
