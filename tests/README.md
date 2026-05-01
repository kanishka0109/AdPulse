# Tests

| Folder | Type | Needs DB? |
|---|---|---|
| `unit/` | pure-Python tests for cleaning fns + SQL guardrail | no |
| `ml/` | feature builders | yes (skipped if missing) |
| `integration/` | full ETL run + every analysis SQL | yes (skipped if missing) |

Run all: `pytest -q`
Just unit: `pytest tests/unit -q`
With coverage: `pytest --cov`

Integration tests auto-skip if MySQL is unreachable, so the unit suite is
safe to run on any laptop.
