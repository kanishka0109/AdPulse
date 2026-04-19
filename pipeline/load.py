"""
SQLAlchemy engine factory and upsert helpers for each target MySQL table. Idempotent by design so the pipeline can be re-run safely without duplicating rows.
"""
