-- 007_fact_customer_behavior.sql
USE adpulse;

CREATE TABLE IF NOT EXISTS fact_customer_behavior (
    behavior_id           BIGINT       NOT NULL AUTO_INCREMENT,
    customer_id           BIGINT       NOT NULL,
    recency_days          INT          NULL,
    num_purchases         INT          NOT NULL DEFAULT 0,
    num_deals_purchases   INT          NOT NULL DEFAULT 0,
    num_web_purchases     INT          NOT NULL DEFAULT 0,
    num_catalog_purchases INT          NOT NULL DEFAULT 0,
    num_store_purchases   INT          NOT NULL DEFAULT 0,
    total_spend           DECIMAL(14,2) NOT NULL DEFAULT 0,
    spend_wines           DECIMAL(12,2) NOT NULL DEFAULT 0,
    spend_fruits          DECIMAL(12,2) NOT NULL DEFAULT 0,
    spend_meat            DECIMAL(12,2) NOT NULL DEFAULT 0,
    spend_fish            DECIMAL(12,2) NOT NULL DEFAULT 0,
    spend_sweets          DECIMAL(12,2) NOT NULL DEFAULT 0,
    spend_gold            DECIMAL(12,2) NOT NULL DEFAULT 0,
    web_visits            INT          NOT NULL DEFAULT 0,
    accepted_campaigns    INT          NOT NULL DEFAULT 0,
    complained            TINYINT(1)   NOT NULL DEFAULT 0,
    response_last_campaign TINYINT(1)  NOT NULL DEFAULT 0,
    last_purchase_date    DATE         NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (behavior_id),
    UNIQUE KEY uk_fcb_customer (customer_id),
    KEY ix_fcb_recency (recency_days),
    KEY ix_fcb_spend (total_spend),
    CONSTRAINT fk_fcb_customer
        FOREIGN KEY (customer_id) REFERENCES dim_customer (customer_id)
        ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB;
