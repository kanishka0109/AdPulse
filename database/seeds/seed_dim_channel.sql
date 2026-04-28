-- seed_dim_channel.sql
-- Canonical channel rows. Idempotent: re-runs are safe.
USE adpulse;

INSERT INTO dim_channel (channel_name, channel_type) VALUES
    ('Facebook',    'paid_social'),
    ('Instagram',   'paid_social'),
    ('Twitter',     'paid_social'),
    ('YouTube',     'paid_social'),
    ('Pinterest',   'paid_social'),
    ('Google Ads',  'paid_search'),
    ('Email',       'email'),
    ('Website',     'organic'),
    ('Organic',     'organic'),
    ('Other',       'other')
ON DUPLICATE KEY UPDATE channel_type = VALUES(channel_type);
