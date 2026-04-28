"""Alias entry point so `python -m pipeline.run` (used by the Makefile)
forwards to the orchestrator in pipeline.etl.
"""

from pipeline.etl import run

if __name__ == "__main__":
    run()
