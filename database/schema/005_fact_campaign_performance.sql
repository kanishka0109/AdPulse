-- 005_fact_campaign_performance.sql
USE adpulse;

CREATE TABLE IF NOT EXISTS fact_campaign_performance (
    perf_id             BIGINT       NOT NULL AUTO_INCREMENT,
    campaign_id         BIGINT       NOT NULL,
    channel_id          INT          NULL,
    perf_date           DATE         NOT NULL,
    impressions         BIGINT       NOT NULL DEFAULT 0,
    clicks              BIGINT       NOT NULL DEFAULT 0,
    conversions         BIGINT       NOT NULL DEFAULT 0,
    spend               DECIMAL(14,2) NOT NULL DEFAULT 0,
    revenue             DECIMAL(14,2) NOT NULL DEFAULT 0,
    conversion_rate     DECIMAL(8,5) NULL,
    engagement_score    DECIMAL(6,3) NULL,
    roi_reported        DECIMAL(10,4) NULL,
    ctr DECIMAL(10,6) GENERATED ALWAYS AS (
        CASE WHEN impressions > 0 THEN clicks / impressions ELSE NULL END
    ) STORED,
    roas DECIMAL(12,4) GENERATED ALWAYS AS (
        CASE WHEN spend > 0 THEN revenue / spend ELSE NULL END
    ) STORED,
    created_at          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (perf_id),
    KEY ix_fcp_campaign (campaign_id),
    KEY ix_fcp_channel (channel_id),
    KEY ix_fcp_date (perf_date),
    KEY ix_fcp_campaign_date (campaign_id, perf_date),
    CONSTRAINT fk_fcp_campaign
        FOREIGN KEY (campaign_id) REFERENCES dim_campaign (campaign_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_fcp_channel
        FOREIGN KEY (channel_id) REFERENCES dim_channel (channel_id)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
