# Database

Star schema for AdPulse. All DDL is idempotent.

## Load order
1. `schema/001_create_database.sql`
2. `schema/002_dim_channel.sql` … `007_fact_customer_behavior.sql`
3. `seeds/seed_dim_channel.sql`
4. `views/v_*.sql`

`pipeline/load.py:bootstrap_database` applies these in sorted order. Or
manually:
```bash
bash scripts/init_database.sh
```

See `docs/data_model.md` for the full ERD and grain statements.
