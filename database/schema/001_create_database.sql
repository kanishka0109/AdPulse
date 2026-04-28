-- 001_create_database.sql
-- Always applied first. Idempotent.
CREATE DATABASE IF NOT EXISTS adpulse
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE adpulse;
