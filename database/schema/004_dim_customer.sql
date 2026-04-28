-- 004_dim_customer.sql
USE adpulse;

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id           BIGINT       NOT NULL,
    year_birth            INT          NULL,
    age                   INT          NULL,
    education             VARCHAR(64)  NULL,
    marital_status        VARCHAR(64)  NULL,
    income                DECIMAL(12,2) NULL,
    kidhome               INT          NULL,
    teenhome              INT          NULL,
    enrollment_date       DATE         NULL,
    country               VARCHAR(128) NULL,
    region                VARCHAR(128) NULL,
    acquisition_channel   VARCHAR(64)  NULL,
    created_at            TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (customer_id),
    KEY ix_dim_customer_country (country),
    KEY ix_dim_customer_acq (acquisition_channel)
) ENGINE=InnoDB;
