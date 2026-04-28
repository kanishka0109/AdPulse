-- 002_dim_channel.sql
USE adpulse;

CREATE TABLE IF NOT EXISTS dim_channel (
    channel_id      INT          NOT NULL AUTO_INCREMENT,
    channel_name    VARCHAR(64)  NOT NULL,
    channel_type    ENUM('paid_social','paid_search','email','organic','other') NOT NULL,
    created_at      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (channel_id),
    UNIQUE KEY uk_dim_channel_name (channel_name)
) ENGINE=InnoDB;
