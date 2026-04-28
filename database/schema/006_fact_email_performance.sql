-- 006_fact_email_performance.sql
-- Per-customer email engagement (sourced from CRM dataset).
USE adpulse;

CREATE TABLE IF NOT EXISTS fact_email_performance (
    email_perf_id        BIGINT      NOT NULL AUTO_INCREMENT,
    customer_record_id   BIGINT      NOT NULL,
    last_campaign_name   VARCHAR(255) NULL,
    emails_sent          INT         NOT NULL DEFAULT 0,
    emails_delivered     INT         NOT NULL DEFAULT 0,
    emails_opened        INT         NOT NULL DEFAULT 0,
    emails_clicked       INT         NOT NULL DEFAULT 0,
    sends_since_engagement INT       NOT NULL DEFAULT 0,
    lifecycle_stage      VARCHAR(64) NULL,
    marketing_status     VARCHAR(64) NULL,
    latest_source        VARCHAR(128) NULL,
    open_rate DECIMAL(10,6) GENERATED ALWAYS AS (
        CASE WHEN emails_delivered > 0 THEN emails_opened / emails_delivered ELSE NULL END
    ) STORED,
    click_rate DECIMAL(10,6) GENERATED ALWAYS AS (
        CASE WHEN emails_opened > 0 THEN emails_clicked / emails_opened ELSE NULL END
    ) STORED,
    created_at           TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (email_perf_id),
    UNIQUE KEY uk_fep_customer (customer_record_id),
    KEY ix_fep_lifecycle (lifecycle_stage)
) ENGINE=InnoDB;
