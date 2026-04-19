"""
Main ETL orchestration entry point. Reads raw CSVs, calls dataset-specific cleaning functions, validates, and loads cleaned DataFrames into MySQL. Runs via `python -m pipeline.etl` or `make etl`.
"""
