-- 003_dim_campaign.sql
USE adpulse;

CREATE TABLE IF NOT EXISTS dim_campaign (
    campaign_id        BIGINT       NOT NULL,
    campaign_name      VARCHAR(255) NULL,
    company            VARCHAR(255) NULL,
    campaign_type      VARCHAR(64)  NULL,
    campaign_goal      VARCHAR(64)  NULL,
    target_audience    VARCHAR(64)  NULL,
    customer_segment   VARCHAR(64)  NULL,
    location           VARCHAR(128) NULL,
    language           VARCHAR(64)  NULL,
    duration_days      INT          NULL,
    channel_id         INT          NULL,
    start_date         DATE         NULL,
    end_date           DATE         NULL,
    created_at         TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (campaign_id),
    KEY ix_dim_campaign_channel (channel_id),
    KEY ix_dim_campaign_dates (start_date, end_date),
    CONSTRAINT fk_dim_campaign_channel
        FOREIGN KEY (channel_id) REFERENCES dim_channel (channel_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
